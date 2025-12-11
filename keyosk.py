import tkinter as tk
from tkinter import messagebox
from tkinter import Scrollbar, Canvas, Frame

# --- 디자인 상수 ---
BG_COLOR = "#1D2D3E"       # 짙은 남색 배경
FG_COLOR = "#FFFFFF"       # 흰색 글자

# 버튼 색상
BTN_BG_COLOR = "white"
BTN_FG_COLOR = "black"
BTN_ACTIVE_BG = "#E0E0E0"

ORDER_REVIEW_BG = "#2C3E50" # 주문 내역 배경색
PRICE_DISPLAY_COLOR = "#3498DB" # 총 금액 배경색

# 색상 변수
BTN_ACTIVE_COLOR = "#F39C12" # 강조 텍스트 색상 (오렌지색)
BTN_HELP_COLOR = "#E74C3C"   # 경고/에러 메시지 색상 (붉은색)

# 단계 표시 색상
STEP_CURRENT_COLOR = "#FF9F1C"
STEP_DONE_COLOR = "#2ECC71"
STEP_PENDING_COLOR = "#E84D3C"

# 폰트 설정
MAIN_FONT = ("Malgun Gothic", 28, "bold")
SUB_FONT = ("Malgun Gothic", 20, "bold")
BTN_FONT = ("Malgun Gothic", 22, "bold")
MAIN_CHOICE_FONT = ("Malgun Gothic", 36, "bold")
STEP_FONT = ("Malgun Gothic", 18, "bold")
ICON_FONT = ("Malgun Gothic", 60, "bold") 

WIDTH = 1000
HEIGHT = 600

class KioskApp:
    def __init__(self, root):
        self.root = root
        self.root.title("고령자 친화 키오스크 (1000x600)")
        self.root.geometry(f"{WIDTH}x{HEIGHT}")
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(False, False) 

        # 데이터 변수
        self.order_type = ""
        self.current_order = []
        self.current_stage = 1 
        self.timer_id = None 
        self.help_timer_id = None 
        self.phone_number = ""
        self.payment_method = "card" 
        
        # 가격 정보
        self.PRICES = {
            "아메리카노": 4000, "카페라떼": 5000, "바닐라라떼": 5500, "아샷추": 5000, "달고나 라떼": 6000,
            "딸기 케이크": 8000, "초콜릿 케이크": 9000, "고구마 케이크": 8500, "티라미수": 9500, "크로플": 7500,
            "청포도 주스": 6500, "딸기 주스": 6500, "수박 주스": 6500, "오렌지 에이드": 6000, "망고 스무디": 7000,
            "사이즈 UP": 500, "사이즈 DOWN": -500, "샷추가": 500, "토핑추가": 500,
            "M": 0, "L": 500, "S": -500
        }
        self.ORDER_STEPS = ["1.음식 주문", "2.세부사항 선택", "3.결제"] 

        self.screen_1_select_type()

    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        if self.help_timer_id:
            self.root.after_cancel(self.help_timer_id)
            self.help_timer_id = None
        
        self.root.unbind('<Return>')
        self.root.unbind_all("<MouseWheel>") 

    def calculate_total_price(self):
        total = 0
        for item in self.current_order:
            total += item['total_price']
        return total

    # --- 단계 표시 헤더 ---
    def screen_header(self, current_step_index):
        self.current_stage = current_step_index
        header_frame = tk.Frame(self.root, bg=BG_COLOR)
        header_frame.pack(fill='x', pady=5)
        
        for i in range(3):
            header_frame.grid_columnconfigure(i, weight=1)
            
        for i, step in enumerate(self.ORDER_STEPS):
            if i + 1 < self.current_stage:
                color = STEP_DONE_COLOR
            elif i + 1 == self.current_stage:
                color = STEP_CURRENT_COLOR
            else:
                color = STEP_PENDING_COLOR

            tk.Label(header_frame, text=step, font=STEP_FONT, bg=BG_COLOR, fg=color, pady=5).grid(row=0, column=i, sticky='ew')
            
        tk.Frame(self.root, height=2, bg="#4A5C6C").pack(fill='x')

    # --- 스크롤 컨테이너 ---
    def create_scrollable_container(self, parent_frame):
        container = tk.Frame(parent_frame, bg=BG_COLOR)
        container.pack(side="top", fill="both", expand=True, padx=50, pady=(0, 5)) 

        canvas = tk.Canvas(container, bg=BG_COLOR, highlightthickness=0)
        canvas.pack(side="left", fill="both", expand=True)

        scrollbar = Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollbar.pack(side="right", fill="y")
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollable_frame = tk.Frame(canvas, bg=BG_COLOR)
        canvas_frame = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")

        def on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        
        def on_canvas_configure(event):
            canvas.itemconfig(canvas_frame, width=event.width)

        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")

        scrollable_frame.bind("<Configure>", on_frame_configure)
        canvas.bind("<Configure>", on_canvas_configure)
        self.root.bind_all("<MouseWheel>", _on_mousewheel)

        return scrollable_frame

    # --- 수량 조절 위젯 ---
    def create_quantity_selector(self, parent, variable):
        frame = tk.Frame(parent, bg=BG_COLOR)
        def decrease():
            if variable.get() > 1: variable.set(variable.get() - 1)
        def increase():
            variable.set(variable.get() + 1)

        btn_style = {"font": BTN_FONT, "bg": BTN_BG_COLOR, "fg": BTN_FG_COLOR, "bd": 3, "relief": "raised", "width": 3}
        tk.Button(frame, text="➖", command=decrease, **btn_style).pack(side="left", padx=5)
        tk.Label(frame, textvariable=variable, font=MAIN_FONT, bg=BG_COLOR, fg=FG_COLOR, width=3).pack(side="left", padx=5)
        tk.Button(frame, text="➕", command=increase, **btn_style).pack(side="left", padx=5)
        return frame

    # --- [1단계] 매장 / 포장 ---
    def screen_1_select_type(self):
        self.clear_screen()
        self.current_stage = 1 
        tk.Label(self.root, text="식사 장소를 선택해주세요", font=MAIN_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(pady=40)
        frame = tk.Frame(self.root, bg=BG_COLOR)
        frame.pack(expand=True, fill='both', padx=100, pady=30)
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_columnconfigure(1, weight=1)
        frame.grid_rowconfigure(0, weight=1)

        btn_style = { "font": MAIN_CHOICE_FONT, "bg": BTN_BG_COLOR, "fg": BTN_FG_COLOR, "activebackground": BTN_ACTIVE_BG, "bd": 8, "relief": "raised", "cursor": "hand2" }
        tk.Button(frame, text="🏪 매장", command=lambda: self.set_order_type("매장"), **btn_style).grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        tk.Button(frame, text="🎁 포장", command=lambda: self.set_order_type("포장"), **btn_style).grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

    def set_order_type(self, type_str):
        self.order_type = type_str
        self.screen_2_select_menu()

    # --- [2단계] 메뉴 선택 ---
    def screen_2_select_menu(self):
        self.clear_screen()
        self.screen_header(1)
        tk.Button(self.root, text="⬅ 처음으로", command=self.screen_1_select_type,
                  font=("Malgun Gothic", 14), bg=BTN_BG_COLOR, fg=BTN_FG_COLOR, height=1, bd=3, relief="raised").pack(side="bottom", fill='x')

        header_frame = tk.Frame(self.root, bg = BG_COLOR)
        header_frame.pack(fill='x', pady=(10,10))
        header_text = f"[{self.order_type}] 원하시는 메뉴를 선택하세요"
        tk.Label(header_frame, text=header_text, font=MAIN_FONT, bg=BG_COLOR, fg=BTN_ACTIVE_COLOR).pack(side="left", padx=50)

        if self.current_order:
            total_price = self.calculate_total_price()
            tk.Button(header_frame, text=f"🛒 주문 확인 ({total_price:,}원)", command=self.screen_review_order, 
                      font=("Malgun Gothic", 16, "bold"), bg=BTN_BG_COLOR, fg=BTN_FG_COLOR, bd=4, relief="raised").pack(side="right", padx=50, ipady=5)

        menu_frame = tk.Frame(self.root, bg=BG_COLOR)
        menu_frame.pack(expand=True, fill='both', padx=50, pady=20)
        for i in range(2): menu_frame.grid_columnconfigure(i, weight=1)
        for i in range(3): menu_frame.grid_rowconfigure(i, weight=1)

        menu_list = [("☕ 커피 주문\n(인기)", "커피"), ("🍰 디저트 주문", "디저트"), ("🍹 음료 주문", "음료"), ("🙋 직원 호출\n(도움)", "직원호출"), ("🔍 전체 보기", "전체보기")]
        btn_style = { "font": BTN_FONT, "bg": BTN_BG_COLOR, "fg": BTN_FG_COLOR, "activebackground": BTN_ACTIVE_BG, "bd": 4, "relief": "raised", "cursor": "hand2" }

        for idx, (text, category) in enumerate(menu_list):
            r, c = divmod(idx, 2)
            command = None
            if category == "직원호출": command = self.call_staff
            elif category == "전체보기": command = self.screen_view_all
            else: command = lambda c=category: self.screen_menu_grid(c)
            if idx == 4: r, c = 2, 0
            tk.Button(menu_frame, text=text, command=command, **btn_style).grid(row=r, column=c, padx=10, pady=10, sticky="nsew")

    def call_staff(self):
        messagebox.showinfo("직원 호출", "직원을 호출했습니다.\n잠시만 기다려주세요.")

    # --- [2-1단계] 상세 메뉴 목록 ---
    def screen_menu_grid(self, category):
        self.clear_screen()
        self.screen_header(1) 
        tk.Button(self.root, text="⬅ 메뉴 다시 선택", command=self.screen_2_select_menu,
                  font=("Malgun Gothic", 14), bg=BTN_BG_COLOR, fg=BTN_FG_COLOR, height=1, bd=3, relief="raised").pack(side="bottom", fill='x')
        tk.Label(self.root, text=f"{category} 메뉴", font=MAIN_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(side="top", pady=10)
        scrollable_frame = self.create_scrollable_container(self.root)
        
        menu_items = []
        if category == "커피": menu_items = [("아메리카노", "커피"), ("카페라떼", "커피"), ("바닐라라떼", "커피"), ("아샷추", "커피"), ("달고나 라떼", "커피")]
        elif category == "디저트": menu_items = [("딸기 케이크 (인기)", "디저트"), ("초콜릿 케이크", "디저트"), ("고구마 케이크", "디저트"), ("티라미수", "디저트"), ("크로플", "디저트 (인기)")]
        elif category == "음료": menu_items = [("청포도 주스", "음료"), ("딸기 주스 (인기)", "음료"), ("수박 주스", "음료"), ("오렌지 에이드", "음료"), ("망고 스무디", "음료")]

        cols = 2
        for i in range(cols): scrollable_frame.grid_columnconfigure(i, weight=1)
        btn_style = { "font": BTN_FONT, "bg": BTN_BG_COLOR, "fg": BTN_FG_COLOR, "activebackground": BTN_ACTIVE_BG, "bd": 3, "relief": "raised", "height": 3, "wraplength": 150 }

        for i, (name_tag, type) in enumerate(menu_items):
            item_name = name_tag.split(" (")[0]
            price = self.PRICES.get(item_name, 0) 
            if type == "커피": command = lambda n=item_name: self.screen_3_coffee_options(n)
            else: command = lambda n=item_name: self.screen_simple_details(n)
            price_str = f"{price:,}" if isinstance(price, int) else str(price)
            tk.Button(scrollable_frame, text=f"{name_tag}\n{price_str}원", command=command, **btn_style).grid(row=i // cols, column=i % cols, padx=10, pady=10, sticky="nsew")

    # --- [2-2단계] 전체 메뉴 보기 ---
    def screen_view_all(self):
        self.clear_screen()
        self.screen_header(1)
        tk.Button(self.root, text="⬅ 메뉴 다시 선택", command=self.screen_2_select_menu,
                  font=("Malgun Gothic", 14), bg=BTN_BG_COLOR, fg=BTN_FG_COLOR, height=1, bd=3, relief="raised").pack(side="bottom", fill='x')
        tk.Label(self.root, text="전체 메뉴 보기", font=MAIN_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(side="top", pady=10)
        scrollable_frame = self.create_scrollable_container(self.root)
        
        all_items = {
            "커피": [("아메리카노", "커피"), ("카페라떼", "커피"), ("바닐라라떼", "커피"), ("아샷추", "커피"), ("달고나 라떼", "커피")],
            "디저트": [("딸기 케이크 (인기)", "디저트"), ("초콜릿 케이크", "디저트"), ("고구마 케이크", "디저트"), ("티라미수", "디저트"), ("크로플 (인기)", "디저트")],
            "음료": [("청포도 주스", "음료"), ("딸기 주스 (인기)", "음료"), ("수박 주스", "음료"), ("오렌지 에이드", "음료"), ("망고 스무디", "음료")]
        }
        row_index = 0
        btn_style = { "font": BTN_FONT, "bg": BTN_BG_COLOR, "fg": BTN_FG_COLOR, "activebackground": BTN_ACTIVE_BG, "bd": 3, "relief": "raised", "height": 3, "wraplength": 150 }
        
        for category, items in all_items.items():
            tk.Label(scrollable_frame, text=f"--- {category} ---", font=SUB_FONT, bg=BG_COLOR, fg=BTN_ACTIVE_COLOR, anchor='w').grid(row=row_index, column=0, columnspan=2, sticky='ew', pady=(15, 5))
            row_index += 1
            cols = 2
            scrollable_frame.grid_columnconfigure(0, weight=1); scrollable_frame.grid_columnconfigure(1, weight=1)
            for i, (name_tag, type) in enumerate(items):
                item_name = name_tag.split(" (")[0]
                price = self.PRICES.get(item_name, 0)
                if type == "커피": command = lambda n=item_name: self.screen_3_coffee_options(n)
                else: command = lambda n=item_name: self.screen_simple_details(n)
                price_str = f"{price:,}" if isinstance(price, int) else str(price)
                tk.Button(scrollable_frame, text=f"{name_tag}\n{price_str}원", command=command, **btn_style).grid(row=row_index, column=i % cols, padx=10, pady=10, sticky="nsew")
                if (i + 1) % cols == 0 or (i + 1) == len(items): row_index += 1

    # --- [3단계] 커피 상세 ---
    def screen_3_coffee_options(self, item_name):
        self.clear_screen()
        self.screen_header(2) 
        self.item_name = item_name
        tk.Button(self.root, text="⬅ 메뉴 다시 선택", command=self.screen_2_select_menu,
                  font=("Malgun Gothic", 14), bg=BTN_BG_COLOR, fg=BTN_FG_COLOR, height=1, bd=3, relief="raised").pack(side="bottom", fill='x')
        tk.Label(self.root, text=f"{item_name} 상세 선택", font=MAIN_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(side="top", pady=10)
        scrollable_frame = self.create_scrollable_container(self.root)
        self.build_coffee_options(scrollable_frame)

    def build_coffee_options(self, frame):
        self.temp_hot_ice = tk.StringVar(value="뜨거운거")
        self.temp_size = tk.StringVar(value="M")    
        self.temp_sweetness = tk.StringVar(value="중간") 
        self.temp_shot = tk.BooleanVar()
        self.temp_topping = tk.BooleanVar()
        self.temp_quantity = tk.IntVar(value=1)

        tk.Label(frame, text="주문이 복잡하세요? 주문 세부사항 선택을 모두 기본값으로 설정해드릴까요?", font=SUB_FONT, bg=BG_COLOR, fg=BTN_ACTIVE_COLOR).pack(anchor="w", pady=(10, 5))
        tk.Button(frame, text="기본값으로 선택", command=lambda: self.set_default_options(), font=BTN_FONT, bg=BTN_BG_COLOR, fg=BTN_FG_COLOR, bd=5, relief="raised").pack(fill='x', pady=(0, 20))
        
        tk.Label(frame, text="1. 수량을 선택하세요", font=SUB_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(anchor="w", pady=5)
        self.create_quantity_selector(frame, self.temp_quantity).pack(anchor="w", pady=5)
        tk.Label(frame, text="2. 온도를 선택하세요", font=SUB_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(anchor="w", pady=(20, 5))
        radio_frame_temp = tk.Frame(frame, bg=BG_COLOR)
        radio_frame_temp.pack(fill='x', pady=5)
        self.create_radio_buttons(radio_frame_temp, self.temp_hot_ice, [("🔥 뜨거운거", "뜨거운거"), ("❄ 차가운거", "차가운거")])
        tk.Label(frame, text="3. 사이즈를 선택하세요", font=SUB_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(anchor="w", pady=(20, 5))
        radio_frame_size = tk.Frame(frame, bg=BG_COLOR)
        radio_frame_size.pack(fill='x', pady=5)
        self.create_radio_buttons(radio_frame_size, self.temp_size, [("☕ 대(L)\n(+500원)", "L"), ("☕ 중(M)\n(기본)", "M"), ("☕ 소(S)\n(-500원)", "S")])
        tk.Label(frame, text="4. 당도를 선택하세요", font=SUB_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(anchor="w", pady=(20, 5))
        radio_frame_sweet = tk.Frame(frame, bg=BG_COLOR)
        radio_frame_sweet.pack(fill='x', pady=5)
        self.create_radio_buttons(radio_frame_sweet, self.temp_sweetness, [("🍫 많이 달게", "많이"), ("🥛 중간", "중간"), ("🌱 덜 달게", "적게")])
        tk.Label(frame, text="5. 추가 선택", font=SUB_FONT, bg=BG_COLOR, fg=BTN_ACTIVE_COLOR).pack(anchor="w", pady=(20, 5))
        check_frame = tk.Frame(frame, bg=BG_COLOR)
        check_frame.pack(fill='x', pady=5)
        self.create_check_buttons(check_frame, self.temp_shot, "☕ 샷 추가 (500원)")
        self.create_check_buttons(check_frame, self.temp_topping, "🧁 토핑 추가 (500원)")
        tk.Button(frame, text="✔ 선택 완료", command=self.process_coffee_order, font=BTN_FONT, bg=BTN_BG_COLOR, fg=BTN_FG_COLOR, height=2, bd=5, relief="raised").pack(fill="x", pady=20)

    def set_default_options(self):
        self.temp_hot_ice.set("뜨거운거")
        self.temp_size.set("M")
        self.temp_sweetness.set("중간")
        self.temp_shot.set(False)
        self.temp_topping.set(False)
        self.temp_quantity.set(1)
        self.screen_3_coffee_options(self.item_name)

    # --- [3-1단계] 간편 선택 ---
    def screen_simple_details(self, name):
        self.clear_screen()
        self.screen_header(2) 
        self.options = []
        tk.Button(self.root, text="⬅ 메뉴 다시 선택", command=self.screen_2_select_menu,
                  font=("Malgun Gothic", 14), bg=BTN_BG_COLOR, fg=BTN_FG_COLOR, height=1, bd=3, relief="raised").pack(side="bottom", fill='x')
        tk.Label(self.root, text=f"{name} 선택", font=MAIN_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(side="top", pady=10)
        frame = tk.Frame(self.root, bg=BG_COLOR)
        frame.pack(expand=True)
        price = self.PRICES[name]
        tk.Label(frame, text=f"가격: {price:,}원", font=SUB_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(pady=20)
        self.temp_quantity = tk.IntVar(value=1)
        tk.Label(frame, text="수량을 선택하세요", font=SUB_FONT, bg=BG_COLOR, fg=BTN_ACTIVE_COLOR).pack(pady=10)
        self.create_quantity_selector(frame, self.temp_quantity).pack(pady=10)
        tk.Button(frame, text="✔ 장바구니 담기", command=lambda: self.confirm_simple_order(name),
                  font=BTN_FONT, bg=BTN_BG_COLOR, fg=BTN_FG_COLOR, height=2, bd=5, relief="raised").pack(pady=40, ipadx=20)

    def confirm_simple_order(self, name):
        quantity = self.temp_quantity.get()
        price = self.PRICES[name]
        total_price = price * quantity
        self.temp_item = { 'name': name, 'options': '기본', 'price': price, 'quantity': quantity, 'total_price': total_price }
        self.screen_3_confirm_add()

    def create_radio_buttons(self, parent, var, options):
        btn_style = { "font": BTN_FONT, "bg": BTN_BG_COLOR, "fg": BTN_FG_COLOR, "selectcolor": BTN_ACTIVE_BG, "indicatoron": 0, "bd": 3, "relief": "raised", "height": 3 }
        for text, value in options:
            tk.Radiobutton(parent, text=text, variable=var, value=value, **btn_style, width=15).pack(side="left", padx=10, expand=True, fill='x')

    def create_check_buttons(self, parent, var, text):
        btn_style = { "font": BTN_FONT, "bg": BTN_BG_COLOR, "fg": BTN_FG_COLOR, "selectcolor": BTN_ACTIVE_BG, "bd": 3, "relief": "raised", "height": 2 }
        tk.Checkbutton(parent, text=text, variable=var, **btn_style).pack(side="left", padx=20, expand=True, fill='x')

    def process_coffee_order(self):
        base_price = self.PRICES[self.item_name]
        item_options = [self.temp_hot_ice.get()]
        final_price = base_price
        option_details = []
        size = self.temp_size.get()
        item_options.append(f"사이즈: {size}")
        final_price += self.PRICES[size] 
        sweetness = self.temp_sweetness.get()
        item_options.append(f"당도: {sweetness}")
        if self.temp_shot.get(): option_details.append("샷추가"); final_price += self.PRICES["샷추가"]
        if self.temp_topping.get(): option_details.append("토핑추가"); final_price += self.PRICES['토핑추가']
        quantity = self.temp_quantity.get()
        final_price = final_price * quantity
        full_options = item_options + option_details
        self.temp_item = { 'name': self.item_name, 'options': ', '.join(full_options), 'price': final_price, 'quantity': quantity, 'total_price': final_price }
        self.screen_3_confirm_add()

    def screen_3_confirm_add(self):
        self.clear_screen()
        self.screen_header(2)
        item = self.temp_item
        tk.Label(self.root, text = "✔ 주문 내역에 추가했습니다.", font=MAIN_FONT, bg=BG_COLOR, fg="#2ECC71").pack(pady=30)
        options_text = f"({item['options']})" if item['options'] != '기본' else "" 
        order_summary = f"{item['name']} {options_text}\n수량: {item['quantity']}개 - {item['total_price']:,}원"
        tk.Label(self.root, text=order_summary, font=SUB_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(pady=20)
        tk.Label(self.root, text="어떤 작업을 계속 진행하시겠습니까?", font=SUB_FONT, bg=BG_COLOR, fg=BTN_ACTIVE_COLOR).pack(pady=40)
        btn_frame = tk.Frame(self.root, bg=BG_COLOR)
        btn_frame.pack(pady=10)
        btn_style = { "font": MAIN_FONT, "bg": BTN_BG_COLOR, "fg": BTN_FG_COLOR, "bd":5, "relief": "raised", "height": 2, "width": 15 }
        tk.Button(btn_frame, text="➕ 추가 구매하기", command=self.add_to_order_and_continue, **btn_style).pack(side="left", padx=20)
        tk.Button(btn_frame, text="✅ 주문 내역 확인", command=self.add_to_order_and_review, **btn_style).pack(side="left", padx=20) 

    def add_to_order_and_continue(self):
        self.current_order.append(self.temp_item)
        self.screen_2_select_menu()

    def add_to_order_and_review(self):
        self.current_order.append(self.temp_item)
        self.screen_review_order()

    # 4단계: 주문 내역 확인
    def screen_review_order(self):
        self.clear_screen()
        self.screen_header(3)
        title_frame = tk.Frame(self.root, bg=BG_COLOR) 
        title_frame.pack(side="top", fill='x', padx=50)
        tk.Label(title_frame, text="주문 내역 확인", font=MAIN_FONT, bg=BG_COLOR, fg=FG_COLOR, pady=10).pack(fill='x')
        tk.Frame(title_frame, height=3, bg=BTN_ACTIVE_COLOR).pack(fill='x', pady=(0, 20))
        bottom_frame = tk.Frame(self.root, bg=BG_COLOR)
        bottom_frame.pack(side="bottom", fill='x', pady=(5, 10), padx=50) 
        tk.Button(bottom_frame, text="⬅ 추가 구매하기", command=self.screen_2_select_menu,
                font=MAIN_FONT, bg=BTN_BG_COLOR, fg=BTN_FG_COLOR, height=2, bd=3, relief="raised").pack(side="left", fill='x', expand=True, padx=(0, 10)) 
        tk.Button(bottom_frame, text="💳 결제하기", command=self.screen_payment_method_choice, 
                font=MAIN_FONT, bg=BTN_BG_COLOR, fg=BTN_FG_COLOR, height=2, bd=5, relief="raised").pack(side="right", fill='x', expand=True, padx=(10, 0))
        total_frame = tk.Frame(self.root, bg=PRICE_DISPLAY_COLOR, height = 70)
        total_frame.pack(side="bottom", fill='x', padx=50, pady=(20, 0)) 
        total_frame.grid_columnconfigure(0, weight=1)
        total_frame.grid_columnconfigure(1, weight = 1)
        tk.Label(total_frame, text="총 결제 금액", font=MAIN_FONT, bg=PRICE_DISPLAY_COLOR, fg=FG_COLOR, anchor='w', padx=20).grid(row=0, column=0, sticky='nsew')
        total_amount_text = f"{self.calculate_total_price():,}원"
        tk.Label(total_frame, text=total_amount_text, font=MAIN_FONT, bg=PRICE_DISPLAY_COLOR, fg=FG_COLOR, anchor='e', padx=20).grid(row=0, column=1, sticky='nsew')
        order_list_frame = self.create_scrollable_container(self.root) 

        if self.current_order:
            for i, item in enumerate(self.current_order): self.create_order_item_row(order_list_frame, item, i)
        else:
            tk.Label(order_list_frame, text="주문 내역이 비어 있습니다.", font=SUB_FONT, bg=ORDER_REVIEW_BG, fg="#AAAAAA", pady=50).pack(fill='x')

    def create_order_item_row(self, parent_frame, item, index):
        row_frame = tk.Frame(parent_frame, bg=ORDER_REVIEW_BG, padx=10, pady=5)
        row_frame.pack(fill='x', pady=5)
        row_frame.grid_columnconfigure(1, weight=3)
        row_frame.grid_columnconfigure(5, weight=1)
        tk.Button(row_frame, text="❌", command=lambda i=index: self.update_quantity(i, 'delete'),
                    font=SUB_FONT, bg=BTN_BG_COLOR, fg=BTN_FG_COLOR, bd=2, relief="raised", width=3).grid(row=0, column=0, padx=(0, 10))
        options_text = f"\n({item['options']})" if item['options'] != '기본' else ""
        display_name = f"{item['name']}{options_text}"
        tk.Label(row_frame, text=display_name, font=SUB_FONT, bg=ORDER_REVIEW_BG, fg=FG_COLOR, anchor='w', justify='left').grid(row=0, column=1, sticky='w')
        tk.Button(row_frame, text="➖", command=lambda i=index: self.update_quantity(i, 'down'),
                font=SUB_FONT, bg=BTN_BG_COLOR, fg=BTN_FG_COLOR, bd=2, relief="raised", width=3).grid(row=0, column=2, padx=(20, 5))
        tk.Label(row_frame, text=item['quantity'], font=SUB_FONT, bg=ORDER_REVIEW_BG, fg=FG_COLOR, width=3).grid(row=0, column=3, padx=5)
        tk.Button(row_frame, text="➕", command=lambda i=index: self.update_quantity(i, 'up'),
                font=SUB_FONT, bg=BTN_BG_COLOR, fg=BTN_FG_COLOR, bd=2, relief="raised", width=3).grid(row=0, column=4, padx=(5, 20))
        tk.Label(row_frame, text=f"{item['total_price']:,}원", font=SUB_FONT, bg=ORDER_REVIEW_BG, fg=BTN_ACTIVE_COLOR, anchor='e').grid(row=0, column=5, sticky='e', padx=10)
        tk.Frame(row_frame, height=1, bg="#4A5C6C").grid(row=1, columnspan=6, sticky='ew', pady=5) 

    def update_quantity(self, index, action): 
        if action == 'delete': self.current_order.pop(index)
        else:
            item = self.current_order[index]
            if action == 'up': item['quantity'] += 1
            elif action == 'down' and item['quantity'] > 1: item['quantity'] -= 1
            elif action == 'down' and item['quantity'] == 1:
                self.current_order.pop(index) 
                self.screen_review_order() 
                return
            item['total_price'] = item['price'] * item['quantity']
        self.screen_review_order() 

    # --- [4.5단계] 결제 수단 선택 ---
    def screen_payment_method_choice(self):
        self.clear_screen()
        self.screen_header(3)
        tk.Label(self.root, text="결제 수단을 선택해주세요", font=MAIN_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(pady=30)
        frame = tk.Frame(self.root, bg=BG_COLOR)
        frame.pack(expand=True)
        methods = [("💳 신용카드", "card"), ("📱 삼성페이", "samsung"), ("🍎 애플페이", "apple"), ("💵 현금", "cash")]
        btn_style = { "font": MAIN_FONT, "bg": BTN_BG_COLOR, "fg": BTN_FG_COLOR, "bd": 5, "relief": "raised", "width": 12, "height": 2 }

        for i, (text, method) in enumerate(methods):
            r, c = divmod(i, 2)
            if method == "cash":
                cmd = self.screen_cash_info
            elif method in ["samsung", "apple"]:
                # [삼성/애플페이] NFC 결제 먼저
                cmd = lambda m=method: self.screen_nfc_payment(m)
            else:
                # [카드] 카드 결제 먼저 (포인트 적립 X)
                cmd = lambda m=method: self.screen_card_payment(m)
            tk.Button(frame, text=text, command=cmd, **btn_style).grid(row=r, column=c, padx=20, pady=20)
        
        tk.Button(self.root, text="⬅ 이전으로", command=self.screen_review_order,
                  font=("Malgun Gothic", 14), bg=BTN_BG_COLOR, fg=BTN_FG_COLOR, height=1, bd=3, relief="raised").pack(side="bottom", fill='x')

    # [삼성/애플페이 전용] NFC 결제 화면 (결제 수단 선택 직후)
    def screen_nfc_payment(self, method):
        self.payment_method = method
        self.clear_screen()
        self.screen_header(3)
        pay_name = "삼성페이" if method == "samsung" else "애플페이"
        
        tk.Label(self.root, text=f"{pay_name} 선택", font=MAIN_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(pady=30)
        tk.Label(self.root, text="스마트폰 뒷면을 NFC 리더기에 대주세요.", font=BTN_FONT, bg=BG_COLOR, fg=BTN_ACTIVE_COLOR).pack(pady=10)
        tk.Label(self.root, text="((( 📱 )))\nNFC", font=ICON_FONT, bg="white", fg="black", width=12, bd=5, relief="ridge").pack(pady=30)
        
        # 엔터 키 바인딩 (결제 완료 시 포인트 적립 화면으로 이동)
        self.root.bind('<Return>', lambda event: self.nfc_payment_success()) 
        self.timer_id = self.root.after(20000, lambda: self.screen_nfc_timeout_modal(method))

    def nfc_payment_success(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.root.unbind('<Return>')
        # 결제 성공 후 -> 포인트 적립 화면으로 이동
        self.screen_point_choice()

    # NFC 타임아웃 처리
    def screen_nfc_timeout_modal(self, method):
        self.root.unbind('<Return>') 
        overlay_frame = tk.Frame(self.root, bg="black", bd=10, relief="raised", padx=40, pady=40)
        overlay_frame.place(relx=0.5, rely=0.5, anchor="center") 
        tk.Label(overlay_frame, text="20초간 응답이 없어 초기화됩니다.", font=SUB_FONT, bg="white", fg="black").pack(pady=10)
        tk.Label(overlay_frame, text="시간을 연장하시겠습니까?", font=BTN_FONT, bg="white", fg=BTN_ACTIVE_COLOR).pack(pady=10)
        tk.Button(overlay_frame, text="시간 연장하기", command=lambda: [overlay_frame.destroy(), self.screen_nfc_payment(method)], 
                  font=BTN_FONT, bg="white", fg="black", bd=5, relief="raised", height=2, width=15).pack(pady=10)
        tk.Button(overlay_frame, text="종료하기", command=self.reset_app, 
                  font=BTN_FONT, bg="white", fg="red", bd=5, relief="raised", height=2, width=15).pack(pady=10)

    # [카드 전용] 카드 결제 화면 (결제 수단 선택 직후)
    def screen_card_payment(self, method="card"):
        self.payment_method = method
        if not self.current_order:
            self.screen_2_select_menu()
            return
        self.clear_screen()
        self.screen_header(3)
        total_amount = self.calculate_total_price()
        
        tk.Label(self.root, text="💳 카드 결제", font=MAIN_FONT, bg=BG_COLOR, fg=BTN_ACTIVE_COLOR).pack(pady=30)
        tk.Label(self.root, text=f"결제 금액: {total_amount:,}원", font=SUB_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(pady=20)
        tk.Label(self.root, text="신용카드를 투입구에 꽂아주세요.", font=BTN_FONT, bg=BG_COLOR, fg="#AAAAAA").pack(pady=10)
        tk.Label(self.root, text="[ 💳 카드 투입구 ]", font=MAIN_FONT, bg="white", fg="black", width=25, bd=5, relief="ridge").pack(pady=30)
        
        self.root.bind('<Return>', lambda event: self.card_payment_success()) 
        self.timer_id = self.root.after(10000, self.screen_card_timeout_modal)

    def card_payment_success(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.root.unbind('<Return>') 
        # 카드 결제 성공 후 -> 포인트 적립 화면으로 이동
        self.screen_point_choice()

    def screen_card_timeout_modal(self):
        self.root.unbind('<Return>') 
        overlay_frame = tk.Frame(self.root, bg="black", bd=10, relief="raised", padx=40, pady=40)
        overlay_frame.place(relx=0.5, rely=0.5, anchor="center") 
        tk.Label(overlay_frame, text="20초간 응답이 없는 경우 초기화됩니다.", font=SUB_FONT, bg="white", fg="black").pack(pady=10)
        tk.Label(overlay_frame, text="결제 대기 시간을 연장하시겠습니까?", font=BTN_FONT, bg="white", fg=BTN_ACTIVE_COLOR).pack(pady=10)
        tk.Button(overlay_frame, text="시간 연장하기", command=lambda: [overlay_frame.destroy(), self.screen_card_payment()], 
                  font=BTN_FONT, bg="white", fg="black", bd=5, relief="raised", height=2, width=15).pack(pady=10)
        tk.Button(overlay_frame, text="종료하기", command=self.reset_app, 
                  font=BTN_FONT, bg="white", fg="red", bd=5, relief="raised", height=2, width=15).pack(pady=10)

    def screen_cash_info(self):
        messagebox.showinfo("현금 결제", "현금 결제는 계산대(카운터)에서 도와드리겠습니다.\n직원에게 문의해주세요.")
        self.reset_app()

    # --- [5단계] 포인트 적립 선택 (공통) ---
    def screen_point_choice(self):
        self.clear_screen()
        self.screen_header(3)
        tk.Label(self.root, text="포인트 적립", font=MAIN_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(pady=30)
        alert_frame = tk.Frame(self.root, bg="white", bd=5, relief="raised", padx=50, pady=30)
        alert_frame.pack(pady=20)
        tk.Label(alert_frame, text="⚠ 포인트 적립하시겠습니까?", font=BTN_FONT, bg="white", fg="black", padx=20, pady=20).pack()
        btn_frame = tk.Frame(alert_frame, bg="white")
        btn_frame.pack(pady=10)
        
        # '예' -> 전화번호 입력
        tk.Button(btn_frame, text="예", command=self.screen_phone_input, 
                  font=BTN_FONT, bg=BTN_BG_COLOR, fg=BTN_FG_COLOR, bd=5, relief="raised", height=2, width=10).pack(side="left", padx=15)
        
        # '아니요' -> 영수증 화면으로 이동
        tk.Button(btn_frame, text="아니요", command=self.post_point_process, 
                  font=BTN_FONT, bg=BTN_BG_COLOR, fg=BTN_FG_COLOR, bd=5, relief="raised", height=2, width=10).pack(side="left", padx=15)

    def post_point_process(self):
        # 포인트 적립 여부와 상관없이 모든 결제(카드/NFC)가 끝났으므로 영수증 화면으로
        self.screen_receipt_choice()

    # --- [5-1단계] 전화번호 입력 ---
    def screen_phone_input(self, error_message=None):
        self.clear_screen()
        self.screen_header(3)
        tk.Label(self.root, text="포인트 적립 - 휴대폰 입력", font=MAIN_FONT, bg=BG_COLOR, fg=BTN_ACTIVE_COLOR).pack(pady=(5, 5))
        self.phone_number = ""
        self.phone_display = tk.StringVar(value="")
        msg_color = BTN_HELP_COLOR if error_message and "잘못" in error_message else "#2ECC71"
        msg_text = error_message if error_message else " "
        self.msg_label = tk.Label(self.root, text=msg_text, font=SUB_FONT, bg=BG_COLOR, fg=msg_color)
        self.msg_label.pack(pady=2)
        if error_message: self.help_timer_id = self.root.after(5000, self.show_help_message)
        tk.Label(self.root, textvariable=self.phone_display, font=MAIN_FONT, bg="white", fg="black", bd=5, relief="sunken", width=15).pack(pady=5)
        keypad_frame = tk.Frame(self.root, bg=BG_COLOR)
        keypad_frame.pack(pady=5, fill='both', expand=True, padx=200)
        for i in range(3): keypad_frame.grid_columnconfigure(i, weight=1)
        for i in range(4): keypad_frame.grid_rowconfigure(i, weight=1)
        keys = [ ('1', 0, 0), ('2', 0, 1), ('3', 0, 2), ('4', 1, 0), ('5', 1, 1), ('6', 1, 2), ('7', 2, 0), ('8', 2, 1), ('9', 2, 2), ('지우기', 3, 0), ('0', 3, 1), ('확인', 3, 2) ]
        for text, r, c in keys:
            if text.isdigit() or text == '0':
                cmd = lambda t=text: self.update_phone_number(t)
                btn_bg = BTN_BG_COLOR
            elif text == '지우기': 
                cmd = lambda: self.update_phone_number('backspace')
                btn_bg = "#FFDDDD" 
            else: 
                cmd = self.check_phone_number
                btn_bg = "#DDFFDD" 
            tk.Button(keypad_frame, text=text, command=cmd, font=("Malgun Gothic", 20, "bold"), fg="black", bg=btn_bg, bd=3, relief="raised").grid(row=r, column=c, padx=5, pady=5, sticky='nsew')

    def show_help_message(self):
        self.msg_label.config(text="직원이 친절하게 도와드리겠습니다.\n잠시만 기다려주세요.", fg="#2ECC71")

    def update_phone_number(self, value):
        if self.help_timer_id:
            self.root.after_cancel(self.help_timer_id)
            self.help_timer_id = None
            self.msg_label.config(text=" ")
        if value == 'backspace': self.phone_number = self.phone_number[:-1]
        elif len(self.phone_number) < 11: self.phone_number += value
        display = self.phone_number
        if len(display) > 3: display = display[:3] + "-" + display[3:]
        if len(display) > 8: display = display[:8] + "-" + display[8:]
        self.phone_display.set(display)

    def check_phone_number(self):
        if not self.phone_number.startswith("010"):
             messagebox.showwarning("입력 오류", "휴대폰 번호는 010으로 시작해야 합니다.\n다시 입력해주세요.")
             self.phone_number = ""
             self.phone_display.set("")
             return
        if len(self.phone_number) < 10: 
            error_msg = "휴대폰 번호 입력 방식이 잘못되었습니다.\n다시 입력해주세요."
            self.screen_phone_input(error_msg)
        else:
            messagebox.showinfo("적립 성공", f"번호: {self.phone_number}로 포인트 적립이 완료되었습니다.")
            self.post_point_process() # 포인트 완료 후 다음 단계로

    def reset_app(self):
        self.current_order = []
        self.screen_1_select_type()

    # --- [7단계] 영수증 출력 선택 ---
    def screen_receipt_choice(self):
        self.clear_screen()
        self.screen_header(3)
        tk.Label(self.root, text="영수증 출력하기", font=MAIN_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(pady=30)
        alert_frame = tk.Frame(self.root, bg="white", bd=5, relief="raised", padx=50, pady=30)
        alert_frame.pack(pady=20)
        tk.Label(alert_frame, text="⚠ 영수증을 출력하시겠습니까?", font=BTN_FONT, bg="white", fg="black", padx=20, pady=20).pack()
        btn_frame = tk.Frame(alert_frame, bg="white")
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="예", command=lambda: self.payment_complete(receipt=True), 
                  font=BTN_FONT, bg="white", fg="black", bd=5, relief="raised", height=2, width=10).pack(side="left", padx=15)
        tk.Button(btn_frame, text="아니요", command=lambda: self.payment_complete(receipt=False), 
                  font=BTN_FONT, bg="white", fg="black", bd=5, relief="raised", height=2, width=10).pack(side="left", padx=15)

    def payment_complete(self, receipt=False): 
        self.current_order = [] 
        if receipt:
            messagebox.showinfo("영수증 출력", "영수증이 출력되었습니다.\n(하단 출구에서 영수증을 가져가세요)")
        self.screen_order_complete()

    # --- [8단계] 주문 완료 화면 ---
    def screen_order_complete(self):
        self.clear_screen()
        self.screen_header(3) #3단계 완료 표시 유지
        order_number = 77 
        frame = tk.Frame(self.root, bg=BG_COLOR, padx=50, pady=50) 
        frame.pack(expand=True, fill='both')
        tk.Label(frame, text="주문이 완료되었습니다.", font=MAIN_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(pady=(20, 5))
        tk.Label(frame, text="주문 번호는", font=MAIN_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(pady=5)
        tk.Label(frame, text=f"{order_number}", font=("Malgun Gothic", 40, "bold"), bg="#FFFF00", fg="black", padx=20).pack(pady=10) 
        tk.Label(frame, text="입니다.", font=MAIN_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(pady=5)
        tk.Label(frame, text="호출 시 메뉴 받는 곳에서 음식을 받아주세요.", font=SUB_FONT, bg=BG_COLOR, fg=FG_COLOR).pack(pady=20)
        tk.Label(frame, text="3초 후 자동 종료됩니다.\n이용해 주셔서 감사합니다.", font=("Malgun Gothic", 12), bg=BG_COLOR, fg="#AAAAAA").pack(pady=10)
        
        tk.Button(frame, text="종료하기", command=self.screen_1_select_type,
                  font=BTN_FONT, bg="white", fg="black", height=2, bd=5, relief="raised", width=20).pack(pady=20)
        self.root.after(3000, self.screen_1_select_type)

if __name__ == "__main__":
    root = tk.Tk()
    app = KioskApp(root)
    root.mainloop()