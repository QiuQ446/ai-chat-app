import sqlite3
import time
import db

conn = sqlite3.connect(db.DB)

start = time.time()
conn.executemany(
    "INSERT INTO messages (role, content) VALUES (?, ?)",
    [("user", f"批量{i}") for i in range(200)]
)
conn.commit()      # 只提交一次
conn.close()

print(f"批量插入 200 条：{(time.time() - start) * 1000:.0f}ms")