import pymssql
import pandas as pd
from tabulate import tabulate

class SQLExecutor:
    """SQL 執行器 - 用於執行各種 SQL 指令"""
    
    def __init__(self, server, user, password, database=None):
        """初始化數據庫連接"""
        self.server = server
        self.user = user
        self.password = password
        self.database = database
        self.connection = None
        self.cursor = None
    
    def connect(self):
        """連接到SQL Server"""
        try:
            self.connection = pymssql.connect(
                server=self.server,
                user=self.user,
                password=self.password,
                database=self.database
            )
            self.cursor = self.connection.cursor()
            print("✓ 連接成功\n")
            return True
        except Exception as e:
            print(f"✗ 連接失敗: {e}\n")
            return False
    
    def execute(self, sql):
        """
        執行SQL指令
        支持: SELECT, CREATE TABLE, INSERT, UPDATE, DELETE, DROP 等
        """
        if not self.connection:
            print("✗ 尚未連接到數據庫，請先執行 connect()\n")
            return None
        
        try:
            sql = sql.strip()
            if not sql:
                print("✗ SQL 指令不能為空\n")
                return None
            
            # 執行SQL
            self.cursor.execute(sql)
            
            # 根據SQL類型處理結果
            sql_upper = sql.upper()
            
            if sql_upper.startswith('SELECT'):
                # 獲取結果
                columns = [desc[0] for desc in self.cursor.description]
                rows = self.cursor.fetchall()
                
                if rows:
                    # 使用 tabulate 顯示結果
                    print(tabulate(rows, headers=columns, tablefmt='grid'))
                    print(f"\n✓ 查詢成功，共 {len(rows)} 筆記錄\n")
                else:
                    print("✓ 查詢成功，但無結果\n")
                
                return rows
            
            elif sql_upper.startswith(('CREATE', 'DROP', 'ALTER', 'INSERT', 'UPDATE', 'DELETE', 'USE')):
                # 這些指令不返回結果集，但會提交事務
                self.connection.commit()
                print(f"✓ 指令執行成功\n")
                return True
            
            else:
                self.connection.commit()
                print(f"✓ 指令執行成功\n")
                return True
        
        except Exception as e:
            print(f"✗ 執行失敗: {e}\n")
            self.connection.rollback()
            return None
    
    def execute_file(self, filename):
        """執行SQL文件"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                sql_content = f.read()
            
            # 分割多個SQL語句（以GO或;分隔）
            statements = sql_content.split(';')
            
            for sql in statements:
                sql = sql.strip()
                if sql and not sql.upper().startswith('--'):
                    print(f"執行: {sql[:50]}...")
                    self.execute(sql)
            
            print(f"✓ 文件 {filename} 執行完成\n")
        
        except Exception as e:
            print(f"✗ 讀取文件失敗: {e}\n")
    
    def interactive_mode(self):
        """交互式模式 - 輸入SQL指令並執行"""
        print("=" * 60)
        print("SQL 執行器 - 交互式模式")
        print("=" * 60)
        print("輸入 SQL 指令（輸入 'exit' 退出，'help' 查看幫助）\n")
        
        while True:
            try:
                sql = input("SQL> ").strip()
                
                if sql.lower() == 'exit':
                    print("\n✓ 已退出交互式模式\n")
                    break
                
                elif sql.lower() == 'help':
                    self.show_help()
                
                elif sql.lower() == 'list':
                    self.list_tables()
                
                elif sql:
                    self.execute(sql)
            
            except KeyboardInterrupt:
                print("\n\n✓ 已退出交互式模式\n")
                break
            except Exception as e:
                print(f"✗ 錯誤: {e}\n")
    
    def show_help(self):
        """顯示幫助信息"""
        help_text = """
╔════════════════════════════════════════════════════════════╗
║                    SQL 執行器幫助                          ║
╠════════════════════════════════════════════════════════════╣
║ 命令:                                                      ║
║   exit     - 退出交互式模式                                 ║
║   help     - 顯示此幫助信息                                 ║
║   list     - 列出所有表格                                   ║
║                                                            ║
║ 支持的SQL操作:                                              ║
║   CREATE TABLE - 建立表格                                   ║
║   INSERT       - 插入數據                                   ║
║   SELECT       - 查詢數據                                   ║
║   UPDATE       - 更新數據                                   ║
║   DELETE       - 刪除數據                                   ║
║   DROP TABLE   - 刪除表格                                   ║
║   ALTER TABLE  - 修改表格結構                               ║
║                                                            ║
║ 示例:                                                      ║
║   CREATE TABLE Users (id INT, name NVARCHAR(100));         ║
║   INSERT INTO Users VALUES (1, 'Alice');                   ║
║   SELECT * FROM Users;                                     ║
║   UPDATE Users SET name='Bob' WHERE id=1;                  ║
║   DELETE FROM Users WHERE id=1;                            ║
╚════════════════════════════════════════════════════════════╝
        """
        print(help_text)
    
    def list_tables(self):
        """列出數據庫中的所有表格"""
        sql = """
        SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES 
        WHERE TABLE_TYPE = 'BASE TABLE'
        """
        try:
            self.cursor.execute(sql)
            tables = self.cursor.fetchall()
            
            if tables:
                print("\n📊 數據庫中的表格:")
                print("-" * 40)
                for i, (table_name,) in enumerate(tables, 1):
                    print(f"  {i}. {table_name}")
                print()
            else:
                print("\n✓ 數據庫中沒有表格\n")
        
        except Exception as e:
            print(f"✗ 查詢失敗: {e}\n")
    
    def close(self):
        """關閉連接"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
            print("✓ 連接已關閉\n")


# 使用示例
if __name__ == "__main__":
    import sys
    
    # 建立執行器
    executor = SQLExecutor(
        server='localhost',
        user='sa',
        password='Ab123456',
        database='master'
    )
    
    # 連接
    if executor.connect():
        # 檢查是否有命令行參數（SQL指令）
        if len(sys.argv) > 1:
            # 執行命令行參數中的SQL
            sql = ' '.join(sys.argv[1:])
            executor.execute(sql)
        else:
            # 進入交互式模式
            executor.interactive_mode()
        
        # 關閉連接
        executor.close()
