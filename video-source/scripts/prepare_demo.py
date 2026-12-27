"""Extra made-up data on top of the demo database: a student with a temporary password, and a complaint to reject."""
import pymysql, bcrypt, glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
db = pymysql.connect(host="127.0.0.1", port=3310, user="root", password="pw", database="complaint_db", autocommit=True); q = db.cursor()
h = bcrypt.hashpw(b"Welcome2024", bcrypt.gensalt(4)).decode()
q.execute("INSERT INTO users(role,reg_no,name,email,password_hash,must_change_password) VALUES('STUDENT','2024-CS-94','Laiba Arif','2024cs94@student.uet.edu.pk',%s,1)", (h,))
q.execute("INSERT INTO complaints(user_id,category_id,description,status,ref_id,assignee_id,created_at) VALUES(12,3,'Please let us keep our bikes inside the lab corridor.','IN_REVIEW','SVP-K7M2XQ9D',3,NOW()-INTERVAL 20 HOUR)")
for f in glob.glob(f"{ROOT}/.token-*"): os.remove(f)
