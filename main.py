import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import sqlite3

# إنشاء اتصال بقاعدة البيانات
conn = sqlite3.connect("inventory.db")

# إنشاء جدول المنتجات إذا لم يكن موجود
conn.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    quantity REAL NOT NULL,
    price REAL NOT NULL,
    image TEXT NOT NULL
)
""")
conn.commit()

# الشاشة الرئيسية
window = tk.Tk()
window.title("نظام إدارة المخزون")
window.geometry("1000x800")

logo_frame = tk.Frame(window, bg="white")
logo_frame.pack(pady=10)

try:
    logo_img = Image.open("logo.png")  
    logo_img = logo_img.resize((150, 150))  # اضبط الحجم حسب الحاجة
    logo_photo = ImageTk.PhotoImage(logo_img)

    logo_label = tk.Label(logo_frame, image=logo_photo, bg="white")
    logo_label.image = logo_photo  # مهم جدًا لحفظ الصورة في الذاكرة
    logo_label.pack()
except Exception as e:
    print("خطأ في تحميل الشعار:", e)

def new_itm_frame():
    frame = tk.Toplevel(window)
    frame.title("إضافة منتج جديد")
    frame.geometry("700x600")
    frame.grab_set()

    logo_frame = tk.Frame(frame, bg="white")
    logo_frame.pack(pady=10)

    tk.Label(frame, text="اسم المنتج:", font=("Arial", 14)).pack(pady=5)

    def validate_name(text):
        return text.replace(" ", "").isalpha() or text == ""

    name_vcmd = (frame.register(validate_name), "%P")
    name_entry = tk.Entry(frame, font=("Arial", 14), validate="key", validatecommand=name_vcmd)
    name_entry.pack(pady=5)

    tk.Label(frame, text="السعر:", font=("Arial", 14)).pack(pady=5)

    def validate_price(text):
        if text == "":
            return True
        try:
            float(text)  
            return True
        except ValueError:
            return False

    price_vcmd = (frame.register(validate_price), "%P")
    price_entry = tk.Entry(frame, font=("Arial", 14), validate="key", validatecommand=price_vcmd)
    price_entry.pack(pady=5)

    tk.Label(frame, text="الكمية:", font=("Arial", 14)).pack(pady=5)

    def validate_quantity(text):
        if text == "":
            return True
        try:
            float(text)  # يسمح بإدخال الأرقام العشرية
            return True
        except ValueError:
            return False

    qty_vcmd = (frame.register(validate_quantity), "%P")
    qty_entry = tk.Entry(frame, font=("Arial", 14), validate="key", validatecommand=qty_vcmd)
    qty_entry.pack(pady=5)

    tk.Label(frame, text="صورة المنتج:", font=("Arial", 14)).pack(pady=5)
    img_path = tk.StringVar()

    def upload_image():
        frame.attributes('-disabled', True)
        path = filedialog.askopenfilename(
            parent=frame,
            title="اختر صورة المنتج",
            filetypes=[("صور", "*.png *.jpg *.jpeg *.gif")]
        )
        frame.attributes('-disabled', False)
        if path:
            img_path.set(path)
            img_label.config(text=f"✔ تم اختيار: {path.split('/')[-1]}")

    tk.Button(frame, text="اختيار الصورة", font=("Arial", 14), command=upload_image).pack(pady=5)
    img_label = tk.Label(frame, text="", font=("Arial", 10), fg="green")
    img_label.pack()

    def save_product():
        name = name_entry.get()
        kmyh = qty_entry.get()
        price = price_entry.get()
        image = img_path.get()
        if not name or not kmyh or not price or not image:
            messagebox.showwarning("تنبيه", "يرجى تعبئة جميع الحقول واختيار صورة.")
            return

        # منع التكرار بالاسم
        existing = conn.execute("SELECT * FROM products WHERE name = ?", (name,)).fetchone()
        if existing:
            messagebox.showerror("خطأ", "يوجد منتج آخر بنفس الاسم.")
            return

        conn.execute(
            "INSERT INTO products (name, quantity, price, image) VALUES (?, ?, ?, ?)",
            (name, int(kmyh), float(price), image)
        )
        conn.commit()
        messagebox.showinfo("تم", "تم حفظ المنتج بنجاح!")
        frame.destroy()

    tk.Button(frame, text="حفظ", font=("Arial", 14), command=save_product).pack(pady=20)
    tk.Button(frame, text="إغلاق", font=("Arial", 14), command=frame.destroy).pack(pady=10)



# تعريف متغير عالمي للاحتفاظ بفريم المخزون
inventory_frame = None

def storig():
    global inventory_frame
    inventory_frame = tk.Toplevel(window)
    inventory_frame.title("المخزون")
    inventory_frame.geometry("800x600")
    inventory_frame.grab_set()
   
    canvas = tk.Canvas(inventory_frame)
    scrollbar = tk.Scrollbar(inventory_frame, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas)

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    cursor = conn.execute("SELECT id, name, quantity, price, image FROM products")

    def delete_product(product_id, frame_to_destroy):
        if messagebox.askyesno("تأكيد", "هل أنت متأكد أنك تريد حذف هذا المنتج؟"):
            conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
            conn.commit()
            frame_to_destroy.destroy()

    for product in cursor:
        item_frame = tk.Frame(scrollable_frame, pady=10)
        item_frame.pack(fill="x", padx=50)

        try:
            img = Image.open(product[4])
            img = img.resize((100, 100))
            img = ImageTk.PhotoImage(img)
            img_label = tk.Label(item_frame, image=img)
            img_label.image = img
            img_label.pack(side="left")
        except:
            tk.Label(item_frame, text="❌ لا يمكن تحميل الصورة", fg="red").pack(side="left")

        text = f"{product[1]}  |  الكمية: {product[2]}  |  السعر: {product[3]} ريال"
        tk.Label(
            item_frame,
            text=text,
            font=("Arial", 18),
            anchor="w",
            justify="left"
        ).pack(side="left", fill="x", expand=True)

        tk.Button(
            item_frame,
            text="🗑 حذف",
            font=("Arial", 14),
            fg="red",
            command=lambda pid=product[0], fr=item_frame: delete_product(pid, fr)
        ).pack(side="right", padx=10)

        tk.Button(
            item_frame,
            text="✏ تعديل",
            font=("Arial", 14),
            fg="blue",
            command=lambda pid=product[0]: edit_product(pid)
        ).pack(side="right", padx=10)

def edit_product(product_id):
    global inventory_frame

    # إغلاق نافذة المخزون إن وُجدت
    if inventory_frame and inventory_frame.winfo_exists():
        inventory_frame.destroy()

    cursor = conn.execute("SELECT name, quantity, price, image FROM products WHERE id = ?", (product_id,))
    product = cursor.fetchone()

    if not product:
        messagebox.showerror("خطأ", "المنتج غير موجود.")
        return

    frame = tk.Toplevel(window)
    frame.title("تعديل المنتج")
    frame.geometry("700x600")
    frame.grab_set()

    # ===== اسم المنتج =====
    tk.Label(frame, text="اسم المنتج:", font=("Arial", 14)).pack(pady=5)

    def validate_name(text):
        return text.replace(" ", "").isalpha() or text == ""

    name_vcmd = (frame.register(validate_name), "%P")
    name_entry = tk.Entry(frame, font=("Arial", 14), validate="key", validatecommand=name_vcmd)
    name_entry.insert(0, product[0])  # <=== تم تصحيح هذا السطر: ملء الاسم تلقائيًا
    name_entry.pack(pady=5)

    # ===== السعر =====
    tk.Label(frame, text="السعر:", font=("Arial", 14)).pack(pady=5)

    def validate_price(text):
        if text == "":
            return True
        try:
            float(text)
            return True
        except ValueError:
            return False

    price_vcmd = (frame.register(validate_price), "%P")
    price_entry = tk.Entry(frame, font=("Arial", 14), validate="key", validatecommand=price_vcmd)
    price_entry.insert(0, str(product[2]))
    price_entry.pack(pady=5)

    # ===== الكمية =====
    tk.Label(frame, text="الكمية:", font=("Arial", 14)).pack(pady=5)
    qty_entry = tk.Entry(frame, font=("Arial", 14), validate="key", validatecommand=price_vcmd)
    qty_entry.insert(0, str(product[1]))
    qty_entry.pack(pady=5)

    # ===== صورة المنتج =====
    tk.Label(frame, text="صورة المنتج:", font=("Arial", 14)).pack(pady=5)
    img_path = tk.StringVar(value=product[3])
    img_label = tk.Label(frame, text=f"✔ حالياً: {product[3].split('/')[-1]}", font=("Arial", 10), fg="green")
    img_label.pack()

    def upload_image():
        path = filedialog.askopenfilename(
            parent=frame,
            title="اختر صورة المنتج",
            filetypes=[("صور", "*.png *.jpg *.jpeg *.gif")]
        )
        if path:
            img_path.set(path)
            img_label.config(text=f"✔ تم اختيار: {path.split('/')[-1]}")

    tk.Button(frame, text="اختيار صورة", font=("Arial", 14), command=upload_image).pack(pady=5)

    # ===== زر التحديث =====
    def update_product():
        name = name_entry.get().strip()
        qty = qty_entry.get().strip()
        price = price_entry.get().strip()
        image = img_path.get().strip()

        if not name or not qty or not price or not image:
            messagebox.showwarning("تنبيه", "يرجى تعبئة جميع الحقول.")
            return

        try:
            qty_val = int(qty)
            price_val = float(price)
        except ValueError:
            messagebox.showerror("خطأ", "القيمة المدخلة غير صالحة للكمية أو السعر.")
            return

        # التحقق من تكرار الاسم (لمنتجات أخرى)
        existing = conn.execute(
            "SELECT * FROM products WHERE name = ? AND id != ?",
            (name, product_id)
        ).fetchone()
        if existing:
            messagebox.showerror("خطأ", "يوجد منتج آخر بنفس الاسم.")
            return

        conn.execute(
            "UPDATE products SET name = ?, quantity = ?, price = ?, image = ? WHERE id = ?",
            (name, qty_val, price_val, image, product_id)
        )
        conn.commit()
        messagebox.showinfo("تم", "تم تعديل المنتج بنجاح.")
        frame.destroy()

    tk.Button(frame, text="تحديث", font=("Arial", 14), command=update_product).pack(pady=20)
    tk.Button(frame, text="إغلاق", font=("Arial", 14), command=frame.destroy).pack(pady=10)


def fondrs():
    frame = tk.Toplevel(window)
    frame.title("المطورون")
    frame.geometry("800x600")
    frame.grab_set()

    
    tk.Label(frame,text= "email:  dkheldodo@gmail.com    "+"دخيل فهد الدوسري",font=("Arial", 18),).place(x=150, y=200)
    tk.Label(frame,text= "email:  Hassan77x77@gmail.com  "+"حسان عبد المحسن المطيري",font=("Arial", 18),).place(x=125, y=300)
    tk.Label(frame,text="email:  nasserabdul6083@gmail.com "+"ناصر عبد الرحمن ابالحسن",font=("Arial", 18),).place(x=125, y=400)
    

# أزرار الشاشة الرئيسية
tk.Button(window, text="اضافة منتج جديد", font=("Arial", 26), command=new_itm_frame).place(x=400, y=200, width=200, height=100)
tk.Button(window, text="المخزون", font=("Arial", 26), command=storig).place(x=400, y=300, width=200, height=100)
tk.Button(window, text="المطورون", font=("Arial", 26), command=fondrs).place(x=400, y=400, width=200, height=100)


window.mainloop()

445950118@psau.edu.sa
