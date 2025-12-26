from tkinter import *
from tkinter import messagebox
import sqlite3
import os
from datetime import datetime

# -------------------- 가상 키보드 클래스 --------------------
class VirtualKeyboard:
    def __init__(self, parent):
        self.parent = parent
        self.keyboard_window = None
        self.target_entry = None
        
    def show_keyboard(self, entry_widget):
        """가상 키보드 표시"""
        print(f"=== 가상 키보드 표시 요청 ===")  # 디버깅용
        print(f"엔트리 위젯: {entry_widget}")  # 디버깅용
        print(f"현재 키보드 창 상태: {self.keyboard_window}")  # 디버깅용
        
        # 이미 키보드가 열려있으면 닫기
        if self.keyboard_window is not None:
            self.hide_keyboard()
            
        self.target_entry = entry_widget
        print("키보드 창을 생성합니다...")  # 디버깅용
        
        self.keyboard_window = Toplevel(self.parent)
        self.keyboard_window.title("Virtual Keyboard")
        self.keyboard_window.geometry("600x200")
        self.keyboard_window.resizable(False, False)
        print("기본 창 설정 완료")  # 디버깅용
        
        # 키보드 레이아웃 생성 (먼저)
        self.create_keyboard_layout()
        print("키보드 레이아웃 생성 완료")  # 디버깅용
        
        # 이벤트 바인딩
        self.keyboard_window.protocol("WM_DELETE_WINDOW", self.hide_keyboard)
        self.keyboard_window.bind("<Escape>", lambda e: self.hide_keyboard())
        self.keyboard_window.bind("<KeyPress-Return>", lambda e: self.hide_keyboard())
        print("이벤트 바인딩 완료")  # 디버깅용
        
        # 창 표시 설정
        self.keyboard_window.transient(self.parent)
        self.keyboard_window.grab_set()
        self.keyboard_window.focus_set()
        print("창 표시 설정 완료")  # 디버깅용
        
        print("가상 키보드 창이 생성되었습니다.")  # 디버깅용
        
    def create_keyboard_layout(self):
        """Qwerty 한글 키보드 레이아웃 생성"""
        print("키보드 레이아웃을 생성합니다...")  # 디버깅용
        
        # 숫자 행 (1-0)
        number_frame = Frame(self.keyboard_window)
        number_frame.pack(pady=20)
        print("숫자 프레임 생성 완료")  # 디버깅용
        
        numbers = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0']
        for i, num in enumerate(numbers):
            btn = Button(number_frame, text=num, width=6, height=4, command=lambda n=num: self.insert_text(n))
            btn.grid(row=0, column=i, padx=0, pady=20)
        
        # 특수 키 행
        special_frame = Frame(self.keyboard_window)
        special_frame.pack(pady=1)
        print("특수 키 프레임 생성 완료")  # 디버깅용
        
        # 백스페이스
        backspace_btn = Button(special_frame, text="Back", width=12, height=2, command=self.backspace)
        backspace_btn.grid(row=0, column=0, padx=1, pady=1)
        

        # 엔터
        enter_btn = Button(special_frame, text="Enter", width=12, height=2, command=self.hide_keyboard)
        enter_btn.grid(row=0, column=2, padx=1, pady=1)
        
        # 나가기
        close_btn = Button(special_frame, text="Close", width=12, height=2, command=self.hide_keyboard)
        close_btn.grid(row=0, column=3, padx=1, pady=1)
        
        # 지우기
        clear_btn = Button(special_frame, text="Clear", width=12, height=2, command=self.clear_text)
        clear_btn.grid(row=0, column=4, padx=1, pady=1)
        
        print("한글 키보드 레이아웃 생성 완료!")  # 디버깅용
        
    def insert_text(self, text):
        """텍스트 삽입"""
        if self.target_entry:
            current_pos = self.target_entry.index(INSERT)
            self.target_entry.insert(current_pos, text)
            
    def backspace(self):
        """백스페이스"""
        if self.target_entry:
            current_pos = self.target_entry.index(INSERT)
            if current_pos > 0:
                self.target_entry.delete(current_pos - 1)
                
    def clear_text(self):
        """전체 텍스트 지우기"""
        if self.target_entry:
            self.target_entry.delete(0, END)
            
    def hide_keyboard(self):
        """가상 키보드 숨기기"""
        print("가상 키보드를 닫습니다.")  # 디버깅용
        if self.keyboard_window:
            self.keyboard_window.destroy()
            self.keyboard_window = None
            self.target_entry = None
            print("가상 키보드가 성공적으로 닫혔습니다.")  # 디버깅용 


DB_NAME="111.db"
# -------------------- DB 함수 --------------------
def db_check(db_name=DB_NAME):
    return os.path.exists(db_name)

def db_create(db_name=DB_NAME):
    try:
        conn = sqlite3.connect(db_name)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS userTable (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                grade INTEGER,
                borrow_datetime TEXT,
                return_datetime TEXT
            )
        """)
        conn.commit()
        conn.close()
        return True
    except:
        return False

def setup_database(db_name=DB_NAME):
    return db_create(db_name)

# -------------------- 데이터 입력/수정 --------------------
def insertdata(db_name=DB_NAME):
    global current_action, stored_grade
    grade_data = ent_grade.get().strip()

    # -------------------- 학번 유효성 검사 --------------------
    if len(grade_data) != 4 or not grade_data.isdigit():
        messagebox.showerror("오류", "올바른 학번을 입력해 주세요")
        return

    first, second, third, fourth = grade_data[0], grade_data[1], grade_data[2], grade_data[3]
    if first not in '123':
        messagebox.showerror("오류", "올바른 학번을 입력해 주세요")
        return
    if second not in '12345':
        messagebox.showerror("오류", "올바른 학번을 입력해 주세요")
        return
    if third not in '012':
        messagebox.showerror("오류", "올바른 학번을 입력해 주세요")
        return
    if fourth not in '0123456789':
        messagebox.showerror("오류", "올바른 학번을 입력해 주세요")
        return
    # -------------------- 학번 유효성 검사 끝 --------------------

    borrow_time_now = datetime.now().strftime("%Y-%m-%d-%H-%M-%a")

    conn = sqlite3.connect(db_name)
    cur = conn.cursor()

    # -------------------- 가장 마지막 행 확인 --------------------
    cur.execute("SELECT return_datetime FROM userTable ORDER BY ROWID DESC LIMIT 1")
    last_row = cur.fetchone()
    if last_row and last_row[0] == "":  # return_datetime 이 공백이면 아직 반납 안 한 상태
        messagebox.showwarning("경고", "이미 대여 중입니다.")
        conn.close()
        return
    # --------------------------------------------------------

    # 새 대여 기록 삽입 (반납시간은 공란)
    sql = "INSERT INTO userTable (grade, borrow_datetime, return_datetime) VALUES (?, ?, ?)"
    cur.execute(sql, (grade_data, borrow_time_now, ""))
    conn.commit()
    conn.close()

    messagebox.showinfo('알림', '대여 기록이 저장되었습니다.')
    
    # 입력 칸 비우기
    ent_grade.delete(0, END)

    # 상태 설정 및 비밀번호 화면으로 이동
    current_action = "borrow"
    stored_grade = grade_data
    show_frame(password_frame)

def reinsertdata(db_name=DB_NAME):
    global current_action, stored_grade
    grade_data = ent_rgrade.get().strip()

    # -------------------- 학번 유효성 검사 --------------------
    if len(grade_data) != 4 or not grade_data.isdigit():
        messagebox.showerror("오류", "올바른 학번을 입력해 주세요")
        return

    first, second, third, fourth = grade_data[0], grade_data[1], grade_data[2], grade_data[3]
    if first not in '123':
        messagebox.showerror("오류", "올바른 학번을 입력해 주세요")
        return
    if second not in '12345':
        messagebox.showerror("오류", "올바른 학번을 입력해 주세요")
        return
    if third not in '012':
        messagebox.showerror("오류", "올바른 학번을 입력해 주세요")
        return
    if fourth not in '0123456789':
        messagebox.showerror("오류", "올바른 학번을 입력해 주세요")
        return
    # -------------------- 학번 유효성 검사 끝 --------------------

    # 입력 칸 비우기
    ent_rgrade.delete(0, END)
    
    # 상태 설정 및 비밀번호 화면으로 이동
    current_action = "return"
    stored_grade = grade_data
    show_frame(password_frame)

def bringdata(db_name=DB_NAME):
    id_datalist, grade_datalist, borrow_datetime_datalist, return_datetime_datalist = [],[],[],[]
    conn = sqlite3.connect(db_name)
    cur = conn.cursor()
    cur.execute("SELECT * FROM userTable")

    id_datalist.append('순서');      grade_datalist.append('학번')
    borrow_datetime_datalist.append('대여날짜')
    return_datetime_datalist.append('반납날짜')

    id_datalist.append('----------'); grade_datalist.append('----------')
    borrow_datetime_datalist.append('----------')
    return_datetime_datalist.append('----------')

    while True:
        row = cur.fetchone()
        if row is None:
            break
        id_datalist.append(str(row[0])); grade_datalist.append(str(row[1]))
        borrow_datetime_datalist.append(str(row[2]))
        return_datetime_datalist.append(str(row[3]))

    # 리스트박스 초기화
    listdata_id.delete(0, END); listdata_grade.delete(0, END)
    listdata_borrow_datetime.delete(0, END)
    listdata_return_datetime.delete(0, END)

    for itemid, itemgrade, itemborrow_datetime, itemreturn_datetime in zip(
        id_datalist, grade_datalist, borrow_datetime_datalist, return_datetime_datalist
    ):
        listdata_id.insert(END, itemid); listdata_grade.insert(END, itemgrade)
        listdata_borrow_datetime.insert(END, itemborrow_datetime)
        listdata_return_datetime.insert(END, itemreturn_datetime)

    conn.close()
#대여화면 이전버튼 함수
def back_grade_show_frame(frame):
    frame.tkraise()
    ent_grade.delete(0, END)
    

#반납화면 이전버튼 함수
def back_return_show_frame(frame):
    frame.tkraise()
    ent_rgrade.delete(0, END)


#비밀번호 이전버튼 함수
def back_password_show_frame(frame):
    frame.tkraise()
    ent_pass.delete(0, END)
    show_frame(main_frame)

#관리자 이전버튼 함수
def back_admin_show_frame(frame):
    frame.tkraise()
    ent_admin_pass.delete(0, END)
    show_frame(main_frame)


# -------------------- GUI --------------------
win = Tk()
win.title("프레임")
win.geometry("1000x300")
win.grid_rowconfigure(0, weight=1)
win.grid_columnconfigure(0, weight=1)

def show_frame(frame):
    frame.tkraise()

start_frame = Frame(win)
main_frame = Frame(win)
grade_frame = Frame(win)
rgrade_frame = Frame(win)
password_frame = Frame(win)
base_frame = Frame(win)
admin_frame = Frame(win)

for frame in [start_frame, main_frame, grade_frame, rgrade_frame, password_frame, base_frame, admin_frame]:
    frame.grid(row=0, column=0, sticky='nsew')

# 가상 키보드 인스턴스 생성
virtual_keyboard = VirtualKeyboard(win)

# 현재 작업 상태 추적 (대여 또는 반납)
current_action = "borrow"  # "borrow" 또는 "return"
stored_grade = ""  # 비밀번호 화면으로 넘어가기 전에 저장할 학번

# ---------- 시작 화면 ----------
start_btn = Button(start_frame, text="시작", command=lambda: show_frame(main_frame))
start_btn.pack(anchor=CENTER, expand=True, pady=10)

# ---------- 메인 화면 ----------
borrow_btn = Button(main_frame, text="대여", command=lambda: show_frame(grade_frame))
borrow_btn.pack(side=LEFT, expand=True, padx=5, pady=10)
return_btn = Button(main_frame, text="반납", command=lambda: show_frame(rgrade_frame))
return_btn.pack(side=LEFT, expand=True, padx=5, pady=10)
admin_btn = Button(main_frame, text="관리자", command=lambda: show_frame(admin_frame))
admin_btn.pack(side=LEFT, expand=True, padx=5, pady=10)
exit_btn = Button(main_frame, text="종료", command=lambda: show_frame(start_frame))
exit_btn.pack(side=LEFT, expand=True, padx=5, pady=10)

# ---------- 대여 화면 ----------
ent_grade = Entry(grade_frame)
ent_grade.pack(side=LEFT, expand=True, padx=10, pady=10)
ent_grade.bind("<Button-1>", lambda e: virtual_keyboard.show_keyboard(ent_grade))
print("ent_grade 바인딩 완료")  # 디버깅용

re_grade_btn=Button(grade_frame, text="이전", command=lambda: back_grade_show_frame(main_frame))
re_grade_btn.pack(side=LEFT, expand=True, padx=10, pady=10)
insert_btn = Button(grade_frame, text="입력", command=insertdata)
insert_btn.pack(side=LEFT, expand=True, padx=10, pady=10)


# ---------- 반납 화면 ----------
ent_rgrade = Entry(rgrade_frame)
ent_rgrade.pack(side=LEFT, expand=True, padx=10, pady=10)
ent_rgrade.bind("<Button-1>", lambda e: virtual_keyboard.show_keyboard(ent_rgrade))


re_regrade_btn=Button(rgrade_frame, text="이전", command= lambda: back_return_show_frame(main_frame))
re_regrade_btn.pack(side=LEFT, expand=True, padx=10, pady=10)
rinsert_btn = Button(rgrade_frame, text="입력", command=reinsertdata)
rinsert_btn.pack(side=LEFT, expand=True, padx=10, pady=10)

# ---------- 비밀번호 화면 ----------
ent_pass = Entry(password_frame)
ent_pass.pack(side=LEFT, expand=True, padx=10, pady=10)
ent_pass.bind("<Button-1>", lambda e: virtual_keyboard.show_keyboard(ent_pass))
def check_password():
    global current_action, stored_grade
    pw = ent_pass.get().strip()
    if pw == "1410":
        messagebox.showinfo("성공", "비번맞음")
        ent_pass.delete(0, END)
        
        # 대여 또는 반납 처리
        if current_action == "return":
            # 반납 처리
            return_time_now = datetime.now().strftime("%Y-%m-%d-%H-%M-%a")
            conn = sqlite3.connect(DB_NAME)
            cur = conn.cursor()
            # 반납시간이 공란인 마지막 기록만 업데이트
            sql = "UPDATE userTable SET return_datetime=? WHERE grade=? AND return_datetime=''"
            cur.execute(sql, (return_time_now, stored_grade, ))
            
            if cur.rowcount > 0:
                messagebox.showinfo('알림', '반납이 완료되었습니다.')
            else:
                messagebox.showwarning('경고', '반납할 기록이 없습니다.')
            
            conn.commit()
            conn.close()
            show_frame(start_frame)
        else:
            # 대여는 이미 insertdata에서 처리되었으므로 시작 화면으로만 이동
            show_frame(start_frame)
        
        # 상태 초기화
        current_action = "borrow"
        stored_grade = ""
    else:
        messagebox.showerror("오류", "비밀번호틀림")
        ent_pass.delete(0, END)

re_pass_btn=Button(password_frame, text="이전", command=lambda: back_password_show_frame(main_frame))
re_pass_btn.pack(side=LEFT, expand=True, padx=10, pady=10)

pass_btn = Button(password_frame, text="입력", command=check_password)
pass_btn.pack(side=LEFT, expand=True, padx=10, pady=10) 

# ---------- 관리자 화면 ----------
re_admin_btn=Button(admin_frame, text="이전", command=lambda: back_admin_show_frame(main_frame))
re_admin_btn.pack(side=LEFT, expand=True, padx=10, pady=10)

ent_admin_pass = Entry(admin_frame)
ent_admin_pass.pack(side=LEFT, expand=True, padx=10, pady=10)
ent_admin_pass.bind("<Button-1>", lambda e: virtual_keyboard.show_keyboard(ent_admin_pass))
def check_admin_password():
    admin_pw = ent_admin_pass.get().strip()
    if admin_pw == "0810":
        messagebox.showinfo("성공", "비번맞음")
        show_frame(base_frame)
    else:
        messagebox.showerror("오류", "비밀번호틀림")
    ent_admin_pass.delete(0, END)

pass_admin_btn = Button(admin_frame, text="입력", command=check_admin_password)
pass_admin_btn.pack(side=LEFT, expand=True, padx=10, pady=10)

# ---------- 관리자 데이터 조회 ----------
top_frame = Frame(base_frame)
top_frame.pack()
bottom_frame = Frame(base_frame)
bottom_frame.pack(side=BOTTOM, fill=BOTH, expand=1)

loadbtn = Button(top_frame, text="조회", command=bringdata)
loadbtn.pack(side=LEFT, expand=True, padx=5, pady=10)
chbtn = Button(top_frame, text="확인", command=lambda: [show_frame(start_frame), clear()])
chbtn.pack(side=LEFT, expand=True, padx=5, pady=10)

listdata_id = Listbox(bottom_frame)
listdata_id.pack(side=LEFT, fill=BOTH, expand=1)
listdata_grade = Listbox(bottom_frame)
listdata_grade.pack(side=LEFT, fill=BOTH, expand=1)
listdata_borrow_datetime = Listbox(bottom_frame)
listdata_borrow_datetime.pack(side=LEFT, fill=BOTH, expand=1)
listdata_return_datetime = Listbox(bottom_frame)
listdata_return_datetime.pack(side=LEFT, fill=BOTH, expand=1)

# ---------- 리스트 초기화 ----------
def clear():
    listdata_id.delete(0, END)
    listdata_grade.delete(0, END)
    listdata_borrow_datetime.delete(0, END)
    listdata_return_datetime.delete(0, END)

# -------------------- 실행 --------------------
setup_database()
show_frame(start_frame)
win.mainloop()