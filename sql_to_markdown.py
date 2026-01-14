import pymssql
import pandas as pd
import sys
import os

class SQLtoMarkdown:
    def __init__(self, server, user, password, database):
        """初始化數據庫連接"""
        self.server = server
        self.user = user
        self.password = password
        self.database = database
        self.connection = None
        self.cursor = None
        self.export_dir = 'export'
        self._ensure_export_dir()
    
    def _ensure_export_dir(self):
        """確保 export 目錄存在"""
        if not os.path.exists(self.export_dir):
            os.makedirs(self.export_dir)
            print(f"✓ 已建立 {self.export_dir} 目錄\n")
    
    def connect(self):
        """連接到SQL Server"""
        try:
            self.connection = pymssql.connect(
                server=self.server,
                user=self.user,
                password=self.password,
                database=self.database,
                autocommit=True
            )
            self.cursor = self.connection.cursor()
            print("✓ 連接成功\n")
            return True
        except Exception as e:
            print(f"✗ 連接失敗: {e}\n")
            return False
    
    def get_table_list(self):
        """獲取數據庫中所有的表格"""
        try:
            query = """
            SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_TYPE = 'BASE TABLE'
            """
            self.cursor.execute(query)
            tables = self.cursor.fetchall()
            return [table[0] for table in tables]
        except Exception as e:
            print(f"✗ 獲取表格列表失敗: {e}\n")
            return []
    
    def get_table_schema(self, table_name):
        """獲取表格的結構信息（Schema）"""
        try:
            query = f"""
            SELECT 
                COLUMN_NAME,
                DATA_TYPE,
                CHARACTER_MAXIMUM_LENGTH,
                IS_NULLABLE,
                COLUMN_DEFAULT
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_NAME = '{table_name}'
            ORDER BY ORDINAL_POSITION
            """
            self.cursor.execute(query)
            columns = self.cursor.fetchall()
            return columns
        except Exception as e:
            print(f"✗ 獲取表格結構失敗: {e}\n")
            return []
    
    def get_primary_key(self, table_name):
        """獲取表格的主鍵信息"""
        try:
            query = f"""
            SELECT COLUMN_NAME
            FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS tc
            JOIN INFORMATION_SCHEMA.KEY_COLUMN_USAGE kcu 
                ON tc.CONSTRAINT_NAME = kcu.CONSTRAINT_NAME
            WHERE tc.TABLE_NAME = '{table_name}' 
            AND tc.CONSTRAINT_TYPE = 'PRIMARY KEY'
            """
            self.cursor.execute(query)
            pk = self.cursor.fetchall()
            return [p[0] for p in pk] if pk else []
        except Exception as e:
            return []
    
    def table_schema_to_markdown(self, table_name):
        """將表格結構轉換為Markdown格式"""
        try:
            schema = self.get_table_schema(table_name)
            primary_keys = self.get_primary_key(table_name)
            
            if not schema:
                return f"# {table_name}\n\n未找到表格結構\n"
            
            # 構建 Markdown 表格
            markdown = f"# {table_name}\n\n## 表格結構\n\n"
            markdown += "| 欄位名稱 | 資料型態 | 長度 | 允許Null | 默認值 | 主鍵 |\n"
            markdown += "|---------|---------|------|---------|--------|------|\n"
            
            for col in schema:
                col_name = col[0]
                data_type = col[1]
                char_length = col[2] if col[2] else "-"
                is_nullable = "✓" if col[3] == "YES" else "✗"
                default_val = col[4] if col[4] else "-"
                is_pk = "✓" if col_name in primary_keys else "-"
                
                markdown += f"| {col_name} | {data_type} | {char_length} | {is_nullable} | {default_val} | {is_pk} |\n"
            
            # 添加主鍵信息
            if primary_keys:
                markdown += f"\n## 主鍵\n\n- {', '.join(primary_keys)}\n"
            
            return markdown
        except Exception as e:
            print(f"✗ 轉換失敗: {e}\n")
            return None
    
    def save_markdown(self, table_name, output_file=None):
        """保存表格結構為Markdown文件到export資料夾"""
        try:
            if output_file is None:
                output_file = f'{table_name}_schema.md'
            
            # 確保檔案名稱中不包含路徑分隔符
            output_file = os.path.basename(output_file)
            
            # 構建完整路徑
            full_path = os.path.join(self.export_dir, output_file)
            
            markdown_content = self.table_schema_to_markdown(table_name)
            if markdown_content is None:
                return False
            
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(markdown_content)
            
            print(f"✓ 已保存至 {full_path}\n")
            return True
        except Exception as e:
            print(f"✗ 保存失敗: {e}\n")
            return False
    
    def show_tables(self):
        """顯示所有表格"""
        tables = self.get_table_list()
        if tables:
            print("📊 數據庫中的表格:")
            print("-" * 40)
            for i, table in enumerate(tables, 1):
                print(f"  {i}. {table}")
            print()
            return tables
        else:
            print("✗ 未找到表格\n")
            return []
    
    def interactive_mode(self):
        """交互式模式 - 選擇表格並轉換"""
        print("=" * 60)
        print("SQL Server 表格結構轉Markdown工具")
        print("=" * 60)
        print()
        
        tables = self.show_tables()
        if not tables:
            return
        
        while True:
            try:
                choice = input("請輸入表格編號 (或輸入 'exit' 退出): ").strip()
                
                if choice.lower() == 'exit':
                    print("\n✓ 已退出\n")
                    break
                
                # 檢查輸入是否為有效數字
                try:
                    index = int(choice) - 1
                    if 0 <= index < len(tables):
                        table_name = tables[index]
                        print(f"\n正在轉換表格: {table_name}")
                        print("-" * 40)
                        
                        # 顯示預覽
                        markdown_content = self.table_schema_to_markdown(table_name)
                        if markdown_content:
                            print(markdown_content)
                            print()
                            
                            # 詢問是否保存
                            save_choice = input("是否保存為 Markdown 文件? (y/n): ").strip().lower()
                            if save_choice == 'y':
                                self.save_markdown(table_name)
                            print()
                    else:
                        print("✗ 編號無效，請重試\n")
                except ValueError:
                    print("✗ 請輸入有效的編號\n")
            
            except KeyboardInterrupt:
                print("\n\n✓ 已退出\n")
                break
            except Exception as e:
                print(f"✗ 錯誤: {e}\n")
    
    def convert_table(self, table_name, output_file=None):
        """直接轉換指定表格結構"""
        print(f"正在轉換表格: {table_name}")
        print("-" * 40)
        
        # 檢查表格是否存在
        tables = self.get_table_list()
        if table_name not in tables:
            print(f"✗ 表格 '{table_name}' 不存在\n")
            print(f"可用的表格: {', '.join(tables)}\n")
            return False
        
        # 轉換並保存
        if self.save_markdown(table_name, output_file):
            
            # 顯示預覽
            markdown_content = self.table_schema_to_markdown(table_name)
            if markdown_content:
                print("📋 Markdown 預覽:")
                print("-" * 40)
                print(markdown_content)
                print()
            return True
        return False
    
    def convert_all_tables(self):
        """轉換所有表格結構"""
        tables = self.get_table_list()
        if not tables:
            print("✗ 未找到表格\n")
            return
        
        print(f"正在轉換 {len(tables)} 個表格...\n")
        
        for table in tables:
            self.save_markdown(table)
        
        print(f"✓ 所有表格已保存至 {self.export_dir} 文件夾\n")
    
    def close(self):
        """關閉連接"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
            print("✓ 連接已關閉\n")


# 使用示例
if __name__ == "__main__":
    converter = SQLtoMarkdown(
        server='localhost',
        user='sa',
        password='Ab123456',
        database='TestDB'
    )
    
    if converter.connect():
        # 檢查是否有命令行參數
        if len(sys.argv) > 1:
            if sys.argv[1].lower() == 'all':
                # 轉換所有表格
                converter.convert_all_tables()
            else:
                # 直接轉換指定表格
                table_name = sys.argv[1]
                output_file = sys.argv[2] if len(sys.argv) > 2 else None
                converter.convert_table(table_name, output_file)
        else:
            # 進入交互式模式
            converter.interactive_mode()
        
        converter.close()