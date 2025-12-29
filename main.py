import sys
import csv
from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

# ================= DATABASE =================
try:
    from backend.db import add_student, get_all_students, delete_student, update_marks
except:
    student_db = []
    def add_student(d): student_db.append(d)
    def get_all_students(): return student_db
    def delete_student(usn):
        global student_db
        student_db = [s for s in student_db if s["_id"] != usn]
    def update_marks(usn, sub, marks):
        for s in student_db:
            if s["_id"] == usn:
                for x in s["subjects"]:
                    if x["name"].lower() == sub.lower():
                        x["marks"] = marks

# ================= GRAPH CANVAS (FIXED) =================
class GraphCanvas(FigureCanvas):
    def __init__(self, parent=None):
        self.fig = Figure(dpi=100)
        self.ax = self.fig.add_subplot(111)
        super().__init__(self.fig)
        self.setParent(parent)

        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.updateGeometry()

    def clear(self):
        self.fig.clear()
        self.ax = self.fig.add_subplot(111)
        self.ax.grid(axis="y", alpha=0.3)

# ================= MAIN APP =================
class StudentApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Student Performance Tracking System")
        self.subjects_data = []
        self.setup_styles()
        self.init_ui()

    # ================= STYLES =================
    def setup_styles(self):
        self.setStyleSheet("""
        QWidget { background:#f5f7fa; font-family:'Segoe UI'; }
        QGroupBox { background:white; border-radius:8px; border:1px solid #ddd; }
        QLineEdit,QComboBox { padding:8px; border-radius:6px; border:2px solid #ddd; }
        QPushButton { padding:10px; border-radius:6px; background:#3498db; color:white; }
        QPushButton:hover { background:#2980b9; }
        QTextEdit { background:white; border-radius:6px; }
        QTableWidget { background:white; border-radius:6px; }
        QHeaderView::section { background:#3498db; color:white; padding:6px; }
        """)

    # ================= UI =================
    def init_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0,0,0,0)

        header = QLabel("📊 Student Performance Tracking System\nAnalyze, Track, and Improve Student Performance")
        header.setAlignment(Qt.AlignCenter)
        header.setFont(QFont("Segoe UI",16,QFont.Bold))
        header.setStyleSheet("background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #3498db, stop:1 #2ecc71); color:white; padding:25px;")
        root.addWidget(header)

        body = QHBoxLayout()
        root.addLayout(body,1)

        self.menu = QListWidget()
        self.menu.addItems(["➕ Add Student","👁 View Students","✏ Update / Delete","📊 Statistics","❓ Help"])
        self.menu.setFixedWidth(260)
        body.addWidget(self.menu)

        self.stack = QStackedWidget()
        body.addWidget(self.stack,1)

        self.build_add()
        self.build_view()
        self.build_update()
        self.build_stats()
        self.build_help()

        self.menu.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.menu.setCurrentRow(0)

    # ================= ADD =================
    def build_add(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        self.usn = QLineEdit(); self.usn.setPlaceholderText("USN")
        self.name = QLineEdit(); self.name.setPlaceholderText("Name")
        self.dept = QComboBox(); self.dept.addItems(["CSE","ISE","ECE","ME","CE","EEE"])
        self.sem = QComboBox(); self.sem.addItems([str(i) for i in range(1,9)])

        self.sub = QComboBox(); self.sub.addItems(["DBMS","CN","OS","DSA","Algo"])
        self.marks = QLineEdit(); self.marks.setPlaceholderText("Marks")
        self.att = QLineEdit(); self.att.setPlaceholderText("Attendance")

        self.sub_list = QListWidget()
        self.progress = QProgressBar()

        add_sub = QPushButton("➕ Add Subject")
        add_sub.clicked.connect(self.add_subject)

        add_stu = QPushButton("✅ Add Student")
        add_stu.clicked.connect(self.add_student)

        for w in [self.usn,self.name,self.dept,self.sem,self.sub,self.marks,self.att,add_sub,self.sub_list,self.progress,add_stu]:
            layout.addWidget(w)

        self.stack.addWidget(page)

    def add_subject(self):
        try:
            m = int(self.marks.text())
            a = int(self.att.text())
            self.subjects_data.append({"name":self.sub.currentText(),"marks":m,"attendance":a})
            self.sub_list.addItem(f"{self.sub.currentText()} : {m}%")
            avg = sum(x["marks"] for x in self.subjects_data)/len(self.subjects_data)
            self.progress.setValue(int(avg))
            self.marks.clear(); self.att.clear()
        except:
            pass

    def add_student(self):
        add_student({
            "_id":self.usn.text(),
            "name":self.name.text(),
            "department":self.dept.currentText(),
            "semester":int(self.sem.currentText()),
            "subjects":self.subjects_data
        })
        self.subjects_data=[]
        self.sub_list.clear()
        self.progress.setValue(0)
        self.usn.clear(); self.name.clear()

    # ================= VIEW =================
    def build_view(self):
        page = QWidget()
        l = QVBoxLayout(page)
        self.table = QTableWidget(0,5)
        self.table.setHorizontalHeaderLabels(["USN","Name","Dept","Sem","Avg"])
        l.addWidget(self.table)
        btn = QPushButton("Refresh")
        btn.clicked.connect(self.load_table)
        l.addWidget(btn)
        self.stack.addWidget(page)

    def load_table(self):
        data = get_all_students()
        self.table.setRowCount(len(data))
        for r,s in enumerate(data):
            avg = sum(x["marks"] for x in s["subjects"])/len(s["subjects"])
            for c,v in enumerate([s["_id"],s["name"],s["department"],s["semester"],f"{avg:.1f}%"]):
                self.table.setItem(r,c,QTableWidgetItem(str(v)))

    # ================= UPDATE =================
    def build_update(self):
        page = QWidget()
        l = QVBoxLayout(page)
        u = QPushButton("Update Marks")
        d = QPushButton("Delete Student")
        u.clicked.connect(self.update_ui)
        d.clicked.connect(self.delete_ui)
        l.addWidget(u); l.addWidget(d)
        self.stack.addWidget(page)

    def update_ui(self):
        usn,ok = QInputDialog.getText(self,"USN","Enter USN")
        if not ok: return
        sub,ok = QInputDialog.getText(self,"Subject","Enter Subject")
        if not ok: return
        m,ok = QInputDialog.getInt(self,"Marks","Enter Marks",0,0,100)
        if ok: update_marks(usn,sub,m)

    def delete_ui(self):
        usn,ok = QInputDialog.getText(self,"Delete","Enter USN")
        if ok: delete_student(usn)

    # ================= STATS (ALL FIXED) =================
    def build_stats(self):
        page = QWidget()
        main = QVBoxLayout(page)

        self.key = QLineEdit()
        self.key.setPlaceholderText("Search USN / Name / Department")
        main.addWidget(self.key)

        btns = QHBoxLayout()
        for t,f in [
            ("Student Performance",self.plot_student),
            ("Department Comparison",self.plot_department),
            ("Grade Distribution",self.plot_grade),
            ("Progress Trend",self.plot_trend)
        ]:
            b = QPushButton(t); b.clicked.connect(f); btns.addWidget(b)
        main.addLayout(btns)

        mid = QHBoxLayout()
        self.canvas = GraphCanvas()
        self.insights = QTextEdit(); self.insights.setReadOnly(True)
        mid.addWidget(self.canvas,3)
        mid.addWidget(self.insights,2)
        main.addLayout(mid,1)

        self.stack.addWidget(page)

    def plot_student(self):
        self.canvas.clear()
        k = self.key.text().lower()
        for s in get_all_students():
            if k in s["_id"].lower() or k in s["name"].lower():
                subs=[x["name"] for x in s["subjects"]]
                marks=[x["marks"] for x in s["subjects"]]
                self.canvas.ax.bar(subs,marks)
                self.canvas.ax.set_ylim(0,100)
                self.canvas.ax.set_title(s["name"])
                self.canvas.draw()
                return
        self.canvas.ax.text(0.5,0.5,"No Student",ha="center")
        self.canvas.draw()

    def plot_department(self):
        self.canvas.clear()
        d=self.key.text().lower()
        names,avgs=[],[]
        for s in get_all_students():
            if d in s["department"].lower():
                names.append(s["name"])
                avgs.append(sum(x["marks"] for x in s["subjects"])/len(s["subjects"]))
        if avgs:
            self.canvas.ax.bar(names,avgs)
            self.canvas.ax.set_ylim(0,100)
            self.canvas.ax.tick_params(axis="x",rotation=30)
        else:
            self.canvas.ax.text(0.5,0.5,"No Data",ha="center")
        self.canvas.draw()

    def plot_grade(self):
        self.canvas.clear()
        g={"A":0,"B":0,"C":0,"D":0,"F":0}
        for s in get_all_students():
            avg=sum(x["marks"] for x in s["subjects"])/len(s["subjects"])
            if avg>=80:g["A"]+=1
            elif avg>=60:g["B"]+=1
            elif avg>=50:g["C"]+=1
            elif avg>=40:g["D"]+=1
            else:g["F"]+=1
        if sum(g.values()):
            self.canvas.ax.pie(g.values(),labels=g.keys(),autopct="%1.1f%%",startangle=90)
            self.canvas.ax.axis("equal")
        else:
            self.canvas.ax.text(0.5,0.5,"No Data",ha="center")
        self.canvas.draw()

    def plot_trend(self):
        self.canvas.clear()
        k=self.key.text().lower()
        for s in get_all_students():
            if k in s["_id"].lower() or k in s["name"].lower():
                marks=[x["marks"] for x in s["subjects"]]
                self.canvas.ax.plot(marks,marker="o")
                self.canvas.ax.set_ylim(0,100)
                self.canvas.draw()
                return
        self.canvas.ax.text(0.5,0.5,"No Student",ha="center")
        self.canvas.draw()

    # ================= HELP =================
    def build_help(self):
        page = QWidget()
        l = QVBoxLayout(page)
        txt = QTextEdit()
        txt.setReadOnly(True)
        txt.setText("Use sidebar to navigate.\nAdd, View, Analyze student performance.")
        l.addWidget(txt)
        self.stack.addWidget(page)

# ================= RUN =================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    win = StudentApp()
    win.showMaximized()   # ✅ FULLSCREEN FIX
    sys.exit(app.exec_())
