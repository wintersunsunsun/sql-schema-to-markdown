import pymssql

def test_connection():
    """測試資料庫連接"""
    try:
        conn = pymssql.connect(
            server='localhost',
            user='sa',
            password='Ab123456',
            database='master',
            autocommit=True  # 使用 autocommit 模式
        )
        print("✓ SQL Server 連接成功")
        return conn
    except Exception as e:
        print(f"✗ 連接失敗: {e}")
        return None

def create_test_database(conn):
    """建立 TestDB 資料庫"""
    try:
        cursor = conn.cursor()
        
        # 檢查 TestDB 是否已存在
        cursor.execute("SELECT name FROM sys.databases WHERE name = 'TestDB'")
        if cursor.fetchone():
            print("✓ TestDB 資料庫已存在")
            cursor.close()
            return True
        
        # 建立資料庫
        cursor.execute("CREATE DATABASE TestDB")
        cursor.close()
        
        print("✓ TestDB 資料庫建立成功")
        return True
    except Exception as e:
        print(f"✗ 建立資料庫失敗: {e}")
        return False

def create_test_tables(conn):
    """在 TestDB 中建立測試表格"""
    try:
        cursor = conn.cursor()
        
        # 切換到 TestDB 資料庫
        cursor.execute("USE TestDB")
        
        # 建立 Users 表格
        cursor.execute("""
            IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'Users')
            CREATE TABLE Users (
                UserID INT PRIMARY KEY IDENTITY(1,1),
                UserName NVARCHAR(100) NOT NULL,
                Email NVARCHAR(100) UNIQUE,
                CreatedDate DATETIME DEFAULT GETDATE(),
                IsActive BIT DEFAULT 1
            )
        """)
        print("✓ Users 表格建立成功")
        
        # 建立 Products 表格
        cursor.execute("""
            IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'Products')
            CREATE TABLE Products (
                ProductID INT PRIMARY KEY IDENTITY(1,1),
                ProductName NVARCHAR(200) NOT NULL,
                Price DECIMAL(10, 2),
                Category NVARCHAR(50),
                Stock INT DEFAULT 0
            )
        """)
        print("✓ Products 表格建立成功")
        
        # 插入測試數據
        cursor.execute("DELETE FROM Products")  # 清空舊數據
        cursor.execute("DELETE FROM Users")
        
        cursor.execute("""
            INSERT INTO Users (UserName, Email) VALUES 
            ('Alice', 'alice@example.com'),
            ('Bob', 'bob@example.com'),
            ('Charlie', 'charlie@example.com')
        """)
        
        cursor.execute("""
            INSERT INTO Products (ProductName, Price, Category, Stock) VALUES
            ('Laptop', 999.99, 'Electronics', 10),
            ('Mouse', 29.99, 'Accessories', 50),
            ('Keyboard', 79.99, 'Accessories', 30)
        """)
        
        print("✓ 測試數據插入成功")
        
        cursor.close()
        return True
    except Exception as e:
        print(f"✗ 建立表格失敗: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("SQL Server 連接及資料庫初始化工具")
    print("=" * 50)
    print()
    
    # 測試連接
    conn = test_connection()
    if not conn:
        exit(1)
    
    print()
    
    # 建立資料庫
    if create_test_database(conn):
        print()
        # 建立表格及插入數據
        create_test_tables(conn)
    
    conn.close()
    print()
    print("✓ 所有操作完成")
    print("=" * 50)