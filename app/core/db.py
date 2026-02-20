import sqlalchemy
from sqlalchemy import create_engine, text
from app.core.settings import get_settings
from app.utils.logger import log

settings = get_settings()

def get_db_engine():
    """创建一个 SQLAlchemy 数据库引擎"""
    # 构建连接字符串: mysql+pymysql://user:password@host:port/dbname
    connection_string = f"mysql+pymysql://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
    try:
        engine = create_engine(connection_string)
        return engine
    except Exception as e:
        log.error(f"Failed to create database engine: {e}")
        raise e

def init_db():
    """
    初始化示例数据库结构。
    如果数据库不存在，尝试创建（需要 root 权限和无数据库连接）。
    如果表不存在，创建示例表 (employees, sales)。
    """
    # 1. 尝试连接 MySQL Server (不指定 DB) 来创建 DB
    root_str = f"mysql+pymysql://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}"
    msg = ""
    try:
        tmp_engine = create_engine(root_str)
        with tmp_engine.connect() as conn:
            conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {settings.DB_NAME}"))
            msg += f"Database '{settings.DB_NAME}' checked/created.\n"
    except Exception as e:
        log.warning(f"Could not create database automatically: {e}. Assuming it exists.")

    # 2. 连接指定 DB 创建表
    try:
        engine = get_db_engine()
        with engine.connect() as conn:
            # 创建员工表
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS employees (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100),
                    department VARCHAR(50),
                    role VARCHAR(50),
                    salary DECIMAL(10, 2),
                    join_date DATE
                )
            """))
            
            # 创建销售记录表
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS sales (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    employee_id INT,
                    amount DECIMAL(10, 2),
                    sale_date DATE,
                    region VARCHAR(50),
                    FOREIGN KEY (employee_id) REFERENCES employees(id)
                )
            """))
            
            # 插入一些模拟数据 (如果表是空的)
            result = conn.execute(text("SELECT COUNT(*) FROM employees"))
            count = result.scalar()
            if count == 0:
                conn.execute(text("""
                    INSERT INTO employees (name, department, role, salary, join_date) VALUES 
                    ('Alice', 'Sales', 'Manager', 9000.00, '2022-01-15'),
                    ('Bob', 'Sales', 'Associate', 5000.00, '2023-03-10'),
                    ('Charlie', 'IT', 'Developer', 8500.00, '2022-06-01'),
                    ('David', 'HR', 'Recruiter', 6000.00, '2021-11-20');
                """))
                conn.execute(text("""
                    INSERT INTO sales (employee_id, amount, sale_date, region) VALUES 
                    (1, 15000.00, '2023-10-01', 'North'),
                    (1, 20000.00, '2023-10-15', 'South'),
                    (2, 5000.00, '2023-10-05', 'East'),
                    (2, 8000.00, '2023-10-20', 'West');
                """))
                conn.commit()
                msg += "Sample data initialized."
    except Exception as e:
        msg += f"Error initializing tables: {e}"
            
    return msg
