# 資料庫資料表轉Markdown表格

本專案提供一套完整的工具，用於管理SQL Server數據庫、執行SQL指令，以及將表格數據轉換為Markdown格式。

## 📋 目錄

- [專案說明](#專案說明)
- [前置要求](#前置要求)
- [安裝步驟](#安裝步驟)
- [Python檔案說明](#python檔案說明)
- [快速開始](#快速開始)
- [故障排除](#故障排除)

---

## 專案說明

本專案包含三個主要功能模塊：

| 功能 | 說明 |
|------|------|
| **數據庫初始化** | 建立TestDB資料庫和示例表格，插入測試數據 |
| **SQL執行器** | 提供交互式界面執行CREATE、SELECT、UPDATE、DELETE等SQL指令 |
| **表格轉換** | 將SQL Server表格數據轉換為Markdown格式並保存 |

---

## 前置要求

### 系統要求

- Python 3.7 或更高版本
- Docker（用於運行SQL Server）

### 支持的操作系統

- macOS
- Linux
- Windows

---

## 安裝步驟

### 1️⃣ 建立Python虛擬環境

```bash
cd /path/to/SqlFormToMarkdown
python3 -m venv .venv
source .venv/bin/activate  # macOS/Linux
# 或
.venv\Scripts\activate  # Windows
```

### 2️⃣ 安裝所需套件

```bash
pip install pymssql pandas tabulate
```

**套件說明：**

| 套件 | 版本 | 用途 |
|------|------|------|
| `pymssql` | 2.3+ | SQL Server Python 驅動 |
| `pandas` | 1.0+ | 數據處理和轉換 |
| `tabulate` | 0.9+ | 美化表格顯示 |

### 3️⃣ 建立Docker SQL Server容器

```bash
docker run -e "ACCEPT_EULA=Y" -e "MSSQL_SA_PASSWORD=Ab123456" \
   -p 1433:1433 --name sql1 --hostname sql1 \
   -d \
   mcr.microsoft.com/mssql/server:2025-latest
```

**驗證容器正常運行：**

```bash
docker ps -a
docker logs sql1
```

### 4️⃣ 測試連接並初始化資料庫

```bash
python test_connect_and_create_test_db_table.py
```

**預期輸出：**

```
==================================================
SQL Server 連接及資料庫初始化工具
==================================================

✓ SQL Server 連接成功

✓ TestDB 資料庫建立成功

✓ Users 表格建立成功
✓ Products 表格建立成功
✓ 測試數據插入成功

✓ 所有操作完成
==================================================
```

---

## Python檔案說明

### 📄 test_connect_and_create_test_db_table.py

**功能：** 測試SQL Server連接並初始化資料庫

**功能詳情：**
- ✅ 測試SQL Server連接
- ✅ 建立 `TestDB` 資料庫
- ✅ 建立 `Users` 和 `Products` 示例表格
- ✅ 插入測試數據

**執行方法：**

```bash
python test_connect_and_create_test_db_table.py
```

**建立的表格結構：**

**Users 表格：**
```
UserID       - INT, 主鍵, 自動遞增
UserName     - NVARCHAR(100), 不能為空
Email        - NVARCHAR(100), 唯一值
CreatedDate  - DATETIME, 默認為當前時間
IsActive     - BIT, 默認1
```

**Products 表格：**
```
ProductID    - INT, 主鍵, 自動遞增
ProductName  - NVARCHAR(200), 不能為空
Price        - DECIMAL(10, 2)
Category     - NVARCHAR(50)
Stock        - INT, 默認0
```

**插入的測試數據：**

Users:
- Alice (alice@example.com)
- Bob (bob@example.com)
- Charlie (charlie@example.com)

Products:
- Laptop ($999.99, Electronics, 10個)
- Mouse ($29.99, Accessories, 50個)
- Keyboard ($79.99, Accessories, 30個)

---

### 📄 sql_executor.py

**功能：** 交互式SQL執行器，支持各類SQL指令

**功能詳情：**
- ✅ 支持 CREATE TABLE 建立表格
- ✅ 支持 SELECT 查詢數據
- ✅ 支持 INSERT 插入數據
- ✅ 支持 UPDATE 更新數據
- ✅ 支持 DELETE 刪除數據
- ✅ 支持 DROP 刪除表格
- ✅ 支持 ALTER 修改表格結構
- ✅ 美化表格顯示（使用tabulate）
- ✅ 交互式命令提示

**執行方法：**

```bash
# 交互式模式
python sql_executor.py

# 直接執行SQL指令
python sql_executor.py "SELECT * FROM Users"
python sql_executor.py "CREATE TABLE Test (id INT, name NVARCHAR(100))"
```

**交互式模式命令：**

| 命令 | 說明 |
|------|------|
| `exit` | 退出交互式模式 |
| `help` | 顯示幫助信息 |
| `list` | 列出所有表格 |
| SQL語句 | 直接執行SQL指令 |

**使用範例：**

```
SQL> CREATE TABLE Students (StudentID INT, Name NVARCHAR(100));
✓ 指令執行成功

SQL> INSERT INTO Students VALUES (1, 'Alice');
✓ 指令執行成功

SQL> SELECT * FROM Students;
✓ 查詢成功，共 1 筆記錄
╒═══════════╤════════╕
│ StudentID │ Name   │
╞═══════════╪════════╡
│         1 │ Alice  │
╘═══════════╧════════╛

SQL> list
📊 數據庫中的表格:
  1. Users
  2. Products
  3. Students

SQL> exit
✓ 已退出交互式模式
```

---

### 📄 sql_to_markdown.py

**功能：** 將SQL Server表格結構（Schema）轉換為Markdown格式

**功能詳情：**
- ✅ 連接到指定資料庫（TestDB）
- ✅ 列出數據庫中所有表格
- ✅ 提取表格結構信息（欄位名稱、資料型態、長度、Null設定、默認值、主鍵）
- ✅ 將表格結構轉換為Markdown格式
- ✅ 自動保存Markdown文件到 `export` 文件夾
- ✅ 支持交互式模式和命令行模式

**執行方法：**

```bash
# 交互式模式（選擇表格）
python sql_to_markdown.py

# 轉換指定表格
python sql_to_markdown.py Users

# 轉換所有表格
python sql_to_markdown.py all

# 指定輸出檔案名稱
python sql_to_markdown.py Users users_schema.md
```

**預期輸出：**

```
✓ 連接成功

✓ export 目錄已存在

✓ 已保存至 export/Users_schema.md

📋 Markdown 預覽:
────────────────────────────────────────
# Users

## 表格結構

| 欄位名稱 | 資料型態 | 長度 | 允許Null | 默認值 | 主鍵 |
|---------|---------|------|---------|--------|------|
| UserID | int | - | ✗ | - | ✓ |
| UserName | nvarchar | 100 | ✗ | - | - |
| Email | nvarchar | 100 | ✓ | - | - |
| CreatedDate | datetime | - | ✓ | (getdate()) | - |
| IsActive | bit | - | ✓ | (1) | - |

## 主鍵

- UserID

✓ 連接已關閉
```

**生成的Markdown文件示例：**

**export/Users_schema.md:**
```markdown
# Users

## 表格結構

| 欄位名稱 | 資料型態 | 長度 | 允許Null | 默認值 | 主鍵 |
|---------|---------|------|---------|--------|------|
| UserID | int | - | ✗ | - | ✓ |
| UserName | nvarchar | 100 | ✗ | - | - |
| Email | nvarchar | 100 | ✓ | - | - |
| CreatedDate | datetime | - | ✓ | (getdate()) | - |
| IsActive | bit | - | ✓ | (1) | - |

## 主鍵

- UserID
```

**export/Products_schema.md:**
```markdown
# Products

## 表格結構

| 欄位名稱 | 資料型態 | 長度 | 允許Null | 默認值 | 主鍵 |
|---------|---------|------|---------|--------|------|
| ProductID | int | - | ✗ | - | ✓ |
| ProductName | nvarchar | 200 | ✗ | - | - |
| Price | decimal | - | ✓ | - | - |
| Category | nvarchar | 50 | ✓ | - | - |
| Stock | int | - | ✓ | (0) | - |

## 主鍵

- ProductID
```

**交互式模式使用流程：**

```
============================================================
SQL Server 表格結構轉Markdown工具
============================================================

✓ export 目錄已存在

📊 數據庫中的表格:
  1. Users
  2. Products

請輸入表格編號 (或輸入 'exit' 退出): 1

正在轉換表格: Users
────────────────────────────────────────
# Users

## 表格結構
[顯示表格結構]

是否保存為 Markdown 文件? (y/n): y
✓ 已保存至 export/Users_schema.md
```

**文件存儲位置：**

所有生成的 Markdown 文件都保存在 `export` 文件夾：

```
SqlFormToMarkdown/
├── sql_to_markdown.py
├── export/                    # 自動建立
│   ├── Users_schema.md
│   ├── Products_schema.md
│   └── ...
└── ...
```

---

## 快速開始

### 完整使用流程

```bash
# 1. 進入項目目錄並激活虛擬環境
cd /Users/leo/OtherProjects/SqlFormToMarkdown
source .venv/bin/activate

# 2. 初始化資料庫（僅需執行一次）
python test_connect_and_create_test_db_table.py

# 3. 在交互式模式中執行SQL
python sql_executor.py
# 輸入: SELECT * FROM Users
# 輸入: list
# 輸入: exit

# 4. 直接執行查詢命令
python sql_executor.py "SELECT * FROM Products"

# 5. 轉換表格為Markdown
python sql_to_markdown.py

# 6. 查看生成的Markdown文件
cat Users.md
cat Products.md
```

### 常見使用場景

**場景1：查詢所有用戶**

```bash
python sql_executor.py "SELECT * FROM Users"
```

**場景2：查詢特定條件的數據**

```bash
python sql_executor.py "SELECT * FROM Products WHERE Price > 50"
```

**場景3：插入新數據**

```bash
python sql_executor.py "INSERT INTO Users (UserName, Email) VALUES ('David', 'david@example.com')"
```

**場景4：更新數據**

```bash
python sql_executor.py "UPDATE Users SET IsActive=0 WHERE UserID=1"
```

**場景5：刪除數據**

```bash
python sql_executor.py "DELETE FROM Users WHERE UserID=1"
```

**場景6：創建新表格**

```bash
python sql_executor.py "CREATE TABLE Orders (OrderID INT PRIMARY KEY, UserID INT, Total DECIMAL(10,2))"
```

**場景7：統計查詢**

```bash
python sql_executor.py "SELECT COUNT(*) as UserCount FROM Users"
python sql_executor.py "SELECT Category, COUNT(*) as Count FROM Products GROUP BY Category"
```

---

## 故障排除

### 連接問題

| 問題 | 原因 | 解決方案 |
|------|------|--------|
| `無法連接到SQL Server` | Docker容器未運行 | 執行 `docker run ...` 命令建立容器 |
| `Connection refused` | SQL Server未啟動 | 檢查容器日誌: `docker logs sql1` |
| `Database not found` | TestDB未建立 | 執行 `python test_connect_and_create_test_db_table.py` |
| `Port 1433 already in use` | 端口被占用 | 使用不同端口: `-p 1434:1433` |

### Python套件問題

| 問題 | 原因 | 解決方案 |
|------|------|--------|
| `ImportError: No module named pymssql` | 虛擬環境未激活或未安裝 | `source .venv/bin/activate && pip install pymssql` |
| `ModuleNotFoundError: No module named pandas` | pandas未安裝 | `pip install pandas` |
| `ModuleNotFoundError: No module named tabulate` | tabulate未安裝 | `pip install tabulate` |

### SQL執行問題

| 問題 | 原因 | 解決方案 |
|------|------|--------|
| `CREATE DATABASE statement not allowed` | 事務問題 | 程式已修復，使用autocommit模式 |
| `Table already exists` | 表格已存在 | 使用 `DROP TABLE TableName` 刪除或使用 `IF NOT EXISTS` 判斷 |
| `Syntax error` | SQL語句語法錯誤 | 檢查SQL語句，使用交互模式測試 |
| `Authentication failed` | 用戶名密碼錯誤 | 確認連接配置中的用戶名和密碼 |

### Docker問題

**查看所有容器：**

```bash
docker ps -a
```

**查看容器日誌：**

```bash
docker logs -f sql1
```

**停止容器：**

```bash
docker stop sql1
```

**重新啟動容器：**

```bash
docker restart sql1
```

**刪除容器：**

```bash
docker rm sql1
```

**完全重建容器：**

```bash
docker rm sql1  # 刪除舊容器
docker run -e "ACCEPT_EULA=Y" -e "MSSQL_SA_PASSWORD=Ab123456" \
   -p 1433:1433 --name sql1 --hostname sql1 \
   -d \
   mcr.microsoft.com/mssql/server:2025-latest
```

---

## 配置說明

### SQL Server 連接參數

所有Python檔案使用以下默認配置：

```python
server='localhost'       # SQL Server 地址
user='sa'               # 用戶名（系統管理員）
password='Ab123456'     # 密碼
database='TestDB'       # 默認數據庫
```

### 修改連接配置

如需修改連接參數，編輯各Python檔案中的連接部分：

**test_connect_and_create_test_db_table.py 中：**

```python
conn = pymssql.connect(
    server='localhost',        # 修改此處
    user='sa',                # 修改此處
    password='Ab123456',      # 修改此處
    database='master',
    autocommit=True
)
```

**sql_executor.py 中：**

```python
executor = SQLExecutor(
    server='localhost',       # 修改此處
    user='sa',               # 修改此處
    password='Ab123456',     # 修改此處
    database='TestDB'
)
```

**sql_to_markdown.py 中：**

```python
converter = SQLtoMarkdown(
    server='localhost',       # 修改此處
    username='sa',           # 修改此處
    password='Ab123456',     # 修改此處
    database='TestDB'
)
```

---

## 安全提示

⚠️ **重要安全提示：**

1. **不要在代碼中硬編碼密碼** - 生產環境應使用環境變量或配置文件
2. **定期修改密碼** - 定期更改SQL Server sa賬户密碼
3. **限制數據庫權限** - 為不同用戶設置最小必要權限
4. **定期備份** - 重要數據需定期備份
5. **避免DELETE操作** - 執行DELETE前確保數據已備份
6. **使用事務** - 複雜操作使用事務確保數據一致性

---

## 最佳實踐

💡 **使用建議：**

1. **開發環境** - 使用Docker運行SQL Server，便於隔離和清理
2. **數據校驗** - 在生產環境執行SQL前，先在測試環境驗證
3. **查詢優化** - 大批量查詢使用INDEX提高效率
4. **監控日誌** - 定期檢查Docker容器和SQL Server日誌
5. **版本控制** - 保存生成的Markdown文件以記錄數據歷史
6. **測試流程** - 先用sql_executor進行小規模測試，再執行完整操作

---

## 常用SQL語句參考

### 基本查詢

```sql
-- 查詢所有用戶
SELECT * FROM Users;

-- 查詢特定列
SELECT UserName, Email FROM Users;

-- 條件查詢
SELECT * FROM Users WHERE IsActive = 1;

-- 排序
SELECT * FROM Users ORDER BY UserID DESC;

-- 分組統計
SELECT Category, COUNT(*) as Count FROM Products GROUP BY Category;
```

### 數據操作

```sql
-- 插入單條記錄
INSERT INTO Users (UserName, Email) VALUES ('Tom', 'tom@example.com');

-- 插入多條記錄
INSERT INTO Users (UserName, Email) VALUES 
('Jerry', 'jerry@example.com'),
('Spike', 'spike@example.com');

-- 更新記錄
UPDATE Users SET IsActive = 0 WHERE UserID = 1;

-- 刪除記錄
DELETE FROM Users WHERE UserID = 1;

-- 清空表格（保留結構）
DELETE FROM Users;
```

### 表格管理

```sql
-- 創建表格
CREATE TABLE Orders (
    OrderID INT PRIMARY KEY IDENTITY(1,1),
    UserID INT,
    Total DECIMAL(10,2),
    OrderDate DATETIME DEFAULT GETDATE()
);

-- 修改表格結構
ALTER TABLE Users ADD Phone NVARCHAR(20);

-- 刪除表格
DROP TABLE Orders;

-- 查看表格結構
EXEC sp_help Users;
```

---

## 許可證

本專案開源，自由使用和修改。

---

## 更新日誌

### v1.0 (2026-01-14)
- ✅ 實現基本SQL執行器
- ✅ 實現數據庫初始化工具
- ✅ 實現表格轉Markdown功能
- ✅ 完整文檔和示例

---

## 聯絡方式

如有問題或建議，歡迎反饋！
