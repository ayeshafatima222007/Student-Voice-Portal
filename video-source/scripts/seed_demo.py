"""Fill a THROWAWAY MySQL on port 3310 with made-up people and complaints.
WARNING: this deletes and recreates complaint_db on that server. Never point it at a real database."""
import os,pymysql,bcrypt,random,subprocess,datetime as D,string
random.seed(11)
c=pymysql.connect(host='127.0.0.1',port=3310,user='root',password='pw',autocommit=True,charset='utf8mb4'); q=c.cursor()
q.execute('DROP DATABASE IF EXISTS complaint_db')
sql='\n'.join(l for l in open(os.environ['SCHEMA'],encoding='utf8') if not l.strip().startswith('--'))
for s in sql.split(';'):
    if s.strip(): q.execute(s)
q.execute('USE complaint_db')
h=bcrypt.hashpw(b'Demo12345',bcrypt.gensalt(4)).decode()
now=D.datetime.now(D.timezone(D.timedelta(hours=5))).replace(tzinfo=None,microsecond=0)
def user(role,name,email,reg=None,active=True,d=40):
    t=now-D.timedelta(days=d)
    q.execute('INSERT INTO users(role,reg_no,name,email,password_hash,must_change_password,is_active,created_at,updated_at) VALUES(%s,%s,%s,%s,%s,0,%s,%s,%s)',(role,reg,name,email,h,active,t,t)); return q.lastrowid
A=user('ADMIN','Dr. Sana Iqbal','super.admin@example.com')
F=user('FOCAL','Bilal Ahmed','focal@example.com'); G=user('GENERAL','Hina Raza','general@example.com'); X=user('EXAM','Usman Tariq','exam@example.com')
names=['Areeba Khan','Hamza Malik','Zoya Siddiqui','Ali Haider','Maryam Aslam','Danish Qureshi','Noor Fatima','Saad Mehmood','Iqra Javed','Taha Yousaf','Hafsa Nadeem','Rayyan Shah']
S=[user('STUDENT',n,f"2024cs{10+i*7}@student.uet.edu.pk",f"2024-CS-{10+i*7}",i!=9,38-i) for i,n in enumerate(names)]
cats={}
for n,d in [('Discipline','Behaviour, harassment, ragging and breaking university rules'),('Scholarship','Scholarships, fee concessions and financial aid'),('General','Classrooms, labs, Wi-Fi, hostel, transport and other general issues'),('Exam','Exam schedules, papers, results and rechecking')]:
    q.execute('INSERT INTO complaint_categories(name,description) VALUES(%s,%s)',(n,d)); cats[n]=q.lastrowid
staff={'Discipline':A,'Scholarship':F,'General':G,'Exam':X}; sname={A:'Dr. Sana Iqbal',F:'Bilal Ahmed',G:'Hina Raza',X:'Usman Tariq'}
used=set(); allev=[]
def ref():
    while True:
        r='SVP-'+''.join(random.choices('ABCDEFGHJKLMNPQRSTUVWXYZ23456789',k=8))
        if r not in used: used.add(r); return r
def notif(u,cid,m,t,read):
    q.execute('INSERT INTO notifications(user_id,complaint_id,message,is_read,created_at,updated_at) VALUES(%s,%s,%s,%s,%s,%s)',(u,cid,m,read,t,t))
R='RESOLVED';P='PENDING';I='IN_REVIEW';J='REJECTED'
# student index, category, status, hours ago, hours to close, text, note
rows=[
(1,'General',R,690,30,'Projector in Lab 3 flickers during morning lectures.','The projector cable was replaced and tested.'),
(2,'Exam',R,650,52,'My mid-term marks for Data Structures are missing on the portal.','The marks were uploaded. Please check the portal again.'),
(3,'Scholarship',R,610,70,'I have not received my need-based scholarship for this semester.','The payment was released to your bank account.'),
(0,'General',R,560,26,'The Wi-Fi in the CS library disconnects every few minutes.','Two new access points were installed in the library. The connection is stable now.'),
(4,'Discipline',R,520,44,'Some students play loud music outside the lecture theatre during classes.','The students were warned and the area is now checked daily.'),
(5,'General',R,480,20,'The water cooler on the second floor has been out of order for a week.','The cooler was repaired and the filter was changed.'),
(6,'Exam',J,450,18,'Please move the final exam to next month.',None),
(7,'Scholarship',R,430,60,'My fee concession form was submitted but the fee slip shows the full amount.','A corrected fee slip was issued.'),
(8,'General',R,400,35,'Three computers in Lab 2 do not start.','All three computers were repaired.'),
(10,'Discipline',J,370,12,'Someone took my seat in the library.',None),
(11,'Exam',R,350,40,'Two of my papers are scheduled at the same time.','The Database paper was moved to the evening slot.'),
(2,'General',R,320,22,'The hostel bus leaves ten minutes before the time on the timetable.','The driver was informed. The bus now leaves on time.'),
(0,'Exam',R,290,31,'I would like my Operating Systems mid-term paper to be rechecked.','The paper was rechecked and 4 marks were added.'),
(3,'General',R,260,28,'The air conditioner in Lecture Theatre 1 is not cooling.','The gas was refilled and the filters were cleaned.'),
(5,'Scholarship',R,230,48,'The scholarship portal does not accept my income certificate.','The file limit was raised. Your certificate is now uploaded.'),
(1,'Exam',R,200,25,'My name is spelled wrong on my admit card.','A new admit card is ready at the exam office.'),
(4,'General',J,170,9,'Please open the cafeteria all night.',None),
(8,'Discipline',R,150,38,'Bikes are parked in front of the emergency exit.','The bikes were removed and a no-parking sign was put up.'),
(0,'General',J,140,8,'Please allow students to park inside the main courtyard.',None),
(6,'Scholarship',I,96,0,'I was shortlisted for the merit scholarship but my name is not on the final list.',None),
(7,'General',I,80,0,'The lights in the parking area do not work after 7 pm.',None),
(2,'Exam',I,70,0,'My attendance is marked short although I submitted a medical certificate.',None),
(10,'Discipline',I,60,0,'A group of senior students is ragging new students near the hostel gate.',None),
(11,'General',I,52,0,'The printer in the CS office has been out of ink for days.',None),
(0,'General',I,46,0,'The power sockets in Lab 4 do not work, so we cannot charge our laptops during practicals.',None),
(3,'Exam',P,30,0,'The result of the Software Engineering quiz has not been announced yet.',None),
(5,'General',P,26,0,'The classroom door of Room 12 does not lock.',None),
(1,'Scholarship',P,22,0,'When will the second installment of the merit scholarship be paid?',None),
(8,'General',P,15,0,'The Wi-Fi password for the new lab was not shared with our section.',None),
(4,'Discipline',P,9,0,'Students from another section keep disturbing our lab session.',None),
(6,'Exam',P,5,0,'The seating plan for Tuesday does not show my registration number.',None),
(11,'Discipline',P,2,0,'A notice board near the main entrance was damaged on purpose.',None),
]
for s,cat,st,ago,close,txt,note in rows:
    t=now-D.timedelta(hours=ago,minutes=random.randint(0,50),seconds=random.randint(0,59)); w=staff[cat]; r=ref()
    taken=t+D.timedelta(hours=min(3,ago/4)); end=t+D.timedelta(hours=close) if close else (taken if st==I else t)
    q.execute('INSERT INTO complaints(user_id,category_id,description,status,ref_id,assignee_id,created_at,updated_at) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)',(S[s],cats[cat],txt,st,r,None if st==P else w,t,end)); cid=q.lastrowid
    if st in(R,J): q.execute('INSERT INTO complaint_resolve_history(student_id,complaint_id,resolver_id,resolution_status,resolution_note,created_at,updated_at) VALUES(%s,%s,%s,%s,%s,%s,%s)',(S[s],cid,w,st,note or '',end,end))
    ev=[(w,f'New {cat} complaint {r} is waiting to be taken.',t,ago>24)]
    if st!=P: ev.append((S[s],f'Your complaint {r} was taken by {sname[w]} and is now In Review.',taken,ago>50))
    if st==R: ev.append((S[s],f'Your complaint {r} was resolved. Open your complaints to read the note.',end,ago>400))
    if st==J: ev.append((S[s],f'Your complaint {r} was rejected.',end,True))
    allev+=[(tt,u,cid,m,rd) for u,m,tt,rd in ev]

for tt,u,cid,m,rd in sorted(allev): notif(u,cid,m,tt,tt<now-D.timedelta(hours=50))
