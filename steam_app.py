import customtkinter as ctk
import requests
import webbrowser
from PIL import Image
from io import BytesIO
from datetime import datetime, timedelta

# إعدادات المظهر
ctk.set_appearance_mode("dark")

class SteamDealsApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("STEAM DEALS - Professional")
        self.geometry("750x850")
        
        # --- الهيدر العلوي ---
        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.pack(fill="x", padx=20, pady=15)

        # زر التحديث (يسار)
        self.refresh_btn = ctk.CTkButton(self.header, text="🔄", width=45, height=45, 
                                        font=("Arial", 20), command=self.get_deals)
        self.refresh_btn.pack(side="left")

        # أيقونة القمر/الشمس (يمين)
        self.theme_btn = ctk.CTkButton(self.header, text="🌙", width=45, height=45,
                                      font=("Arial", 20), fg_color="transparent",
                                      command=self.toggle_theme)
        self.theme_btn.pack(side="right", padx=5)

        # عنوان STEAM DEALS
        self.title_label = ctk.CTkLabel(self.header, text="STEAM DEALS", font=("Impact", 40))
        self.title_label.pack(side="right", padx=15)

        # الخط الفاصل
        self.scratch_line = ctk.CTkFrame(self, height=3, fg_color="white")
        self.scratch_line.pack(fill="x", padx=20, pady=(0, 15))

        # الإطار القابل للتمرير
        self.scrollable_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scrollable_frame.pack(fill="both", expand=True, padx=15, pady=10)

        self.get_deals()

    def toggle_theme(self):
        # معالجة وضوح الخط في وضع "النهار"
        if ctk.get_appearance_mode() == "Dark":
            ctk.set_appearance_mode("light")
            self.theme_btn.configure(text="☀️", text_color="black")
            self.title_label.configure(text_color="black")
            self.scratch_line.configure(fg_color="black")
        else:
            ctk.set_appearance_mode("dark")
            self.theme_btn.configure(text="🌙", text_color="white")
            self.title_label.configure(text_color="white")
            self.scratch_line.configure(fg_color="white")

    def get_deals(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        try:
            url = "https://www.cheapshark.com/api/1.0/deals?storeID=1&upperPrice=40"
            response = requests.get(url)
            deals = response.json()

            for deal in deals[:12]:
                # إطار الكرت
                game_frame = ctk.CTkFrame(self.scrollable_frame, corner_radius=15, 
                                         border_width=1, border_color=("gray70", "gray30"))
                game_frame.pack(pady=10, fill="x", padx=5)

                # --- الصورة ---
                try:
                    img_url = deal['thumb']
                    img_data = requests.get(img_url).content
                    img_res = Image.open(BytesIO(img_data))
                    game_img = ctk.CTkImage(img_res, size=(130, 60))
                    ctk.CTkLabel(game_frame, image=game_img, text="").pack(side="left", padx=15)
                except: pass

                # --- منطقة المعلومات ---
                info_frame = ctk.CTkFrame(game_frame, fg_color="transparent")
                info_frame.pack(side="left", fill="both", expand=True, padx=5)

                # اسم اللعبة (بلون واضح في النهار)
                ctk.CTkLabel(info_frame, text=deal['title'], font=("Arial", 16, "bold"), 
                            text_color=("black", "white"), anchor="w").pack(fill="x", pady=(5,0))

                # النوع والتقييم (أزرق)
                rating = deal.get('steamRatingPercent', '??')
                play_type = "Multiplayer" if int(rating) > 80 else "Single-player"
                ctk.CTkLabel(info_frame, text=f"Rating: {rating}% | {play_type}", 
                            font=("Arial", 12), text_color="#3a86ff").pack(anchor="w")

                # تاريخ الانتهاء (تقريبي بناءً على آخر تحديث من الـ API)
                last_update = datetime.fromtimestamp(deal['lastChange'])
                expiry_date = (last_update + timedelta(days=7)).strftime("%Y-%m-%d")
                ctk.CTkLabel(info_frame, text=f"Expires: {expiry_date}", 
                            font=("Arial", 11), text_color=("gray40", "gray60")).pack(anchor="w")

                # --- منطقة السعر والخصم (يمين) ---
                price_frame = ctk.CTkFrame(game_frame, fg_color="transparent")
                price_frame.pack(side="right", padx=20)

                # الخصم باللون الأصفر (كما طلبت)
                savings = float(deal['savings'])
                ctk.CTkLabel(price_frame, text=f"-{savings:.0f}% OFF", 
                            font=("Arial", 14, "bold"), text_color="#FFD700").pack()

                ctk.CTkLabel(price_frame, text=f"${deal['salePrice']}", 
                            font=("Arial", 22, "bold"), text_color="#ff4d4d").pack()

                ctk.CTkButton(price_frame, text="GET", width=70, height=32, fg_color="#1f538d",
                             command=lambda d=deal['dealID']: webbrowser.open(f"https://www.cheapshark.com/redirect?dealID={d}")).pack(pady=5)

        except:
            ctk.CTkLabel(self.scrollable_frame, text="Error loading deals...").pack()

if __name__ == "__main__":
    app = SteamDealsApp()
    app.mainloop()