import time
import db

db.init_db()

start = time.time()
for i in range(200):
    db.save_message("user", f"消息{i}")
cost = (time.time() - start) * 1000

print(f"200 次插入耗时：{cost:.0f}ms")
print(f"平均每次：{cost/200:.2f}ms")