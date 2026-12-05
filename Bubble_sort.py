
from ursina import *
import time
from threading import Thread

# إعداد التطبيق والنافذة
app = Ursina()
window.title = "Bubble Sort 3D Visualization"
window.borderless = False
window.color = color.black

# إعداد الكاميرا والإضاءة لتبدو مشابهة للمشهد الداكن
camera.position = (3.5, 5, -15)
camera.rotation_x = 15

# إضاءة مسلطة خفيفة
DirectionalLight(y=10, rotation=(45, -45, 45), intensity=0.5)

# بيانات الأعمدة (أرقام عشوائية أو مخصصة)
data = [2, 3, 4, 5, 1, 6, 7, 8]
bars = []

# إنشاء الأرضية/المنصة (The Platform)
platform = Entity(model='cube', scale=(12, 0.3, 3), color=color.gray, position=(3.5, 0, 0))

# إنشاء هيكل الرافعة/الجسر (The Gantry Crane)
gantry_top = Entity(model='cube', scale=(12, 0.15, 0.15), color=color.dark_gray, position=(3.5, 5, 0))
gantry_left = Entity(model='cube', scale=(0.15, 5, 0.15), color=color.dark_gray, position=(-2.5, 2.5, 0))
gantry_right = Entity(model='cube', scale=(0.15, 5, 0.15), color=color.dark_gray, position=(9.5, 2.5, 0))

# الماسح الضوئي (الرافعة المتحركة)
scanner = Entity(model='cube', scale=(1, 0.5, 1), color=color.gray, position=(0, 4.8, 0))
scanner_light_left = Entity(model='cone', scale=(0.8, 4.5, 0.8), color=color.cyan, alpha=0.1, position=(0, 2.5, 0), rotation_x=180)
scanner_light_right = Entity(model='cone', scale=(0.8, 4.5, 0.8), color=color.cyan, alpha=0.1, position=(0, 2.5, 0), rotation_x=180)

# نصوص الشاشة
title_text = Text(text="BUBBLE SORT", scale=3, origin=(0, 0), position=(0, 0.45), color=color.white)
desc_text = Text(text="Repeatedly swaps adjacent out-of-order pairs, letting larger values bubble toward the end.", 
                 scale=1, origin=(0, 0), position=(0, 0.38), color=color.light_gray)
compare_text = Text(text="", scale=2, origin=(0, 0), position=(0, -0.3), color=color.cyan)

# توليد الأعمدة (المكعبات) والأرقام فوقها ثلاثية الأبعاد
def create_bars():
    for i, val in enumerate(data):
        # إنشاء العمود (الارتفاع يتناسب مع القيمة)
        bar = Entity(
            model='cube', 
            color=color.dark_gray, 
            scale=(0.8, val * 0.4, 0.8), # الارتفاع يزداد حسب القيمة
            position=(i, (val * 0.4) / 2 + 0.15, 0)
        )
        # إنشاء الرقم الظاهر على العمود
        text = Text(
            parent=bar,
            text=str(val),
            scale=12,
            color=color.white,
            position=(-0.15, 0.5, -0.55), # موقع الرقم على واجهة العمود
        )
        bars.append(bar)

create_bars()

# دالة التبديل البصري (SWAP ANIMATION)
def visual_swap(i, j):
    # تحريك الرافعة/الماسح الضوئي فوق العنصرين اللذين يتم مقارنتهما
    scanner.x = (bars[i].x + bars[j].x) / 2
    scanner_light_left.x = bars[i].x - scanner.x
    scanner_light_right.x = bars[j].x - scanner.x
    
    # تحديث نص المقارنة في الأسفل
    compare_text.text = f"a[{i}] > a[{j}] ?"
    
    # تلوين الأعمدة الجاري مقارنتها بالأزرق
    bars[i].color = color.cyan
    bars[j].color = color.cyan
    time.sleep(0.5) # وقت للملاحظة البصرية

    # إذا كانت القيمة الأولى أكبر من الثانية، نقوم بالتبديل
    if data[i] > data[j]:
        # تبديل البيانات في المصفوفة
        data[i], data[j] = data[j], data[i]
        
        # تحريك الأعمدة فيزيائياً لتتبادل المواقع بصرياً
        pos_i = bars[i].x
        pos_j = bars[j].x
        
        # تحريك تدريجي (Animation)
        for t in range(10):
            bars[i].x += (pos_j - pos_i) / 10
            bars[j].x -= (pos_j - pos_i) / 10
            time.sleep(0.02)
            
        # تحديث مواقع الكائنات في المصفوفة لتطابق البيانات الجديدة
        bars[i], bars[j] = bars[j], bars[i]
    
    # إعادة الألوان الطبيعية بعد انتهاء المقارنة والتبديل
    bars[i].color = color.dark_gray
    bars[j].color = color.dark_gray
    time.sleep(0.2)

# خوارزمية الترتيب البصرية
def visual_bubble_sort():
    n = len(data)
    for p in range(n - 1):
        swapped = False
        for i in range(n - 1 - p):
            visual_swap(i, i + 1)
            swapped = True
            
        # العناصر التي استقرت في النهاية نلونها بالأخضر (مثل 6, 7, 8 في الصورة)
        bars[n - 1 - p].color = color.green
        
        if not swapped:
            break
            
    # تلوين بقية العناصر بالأخضر عند اكتمال الترتيب بالكامل
    for bar in bars:
        bar.color = color.green
    compare_text.text = "SORTED!"

# زر لبدء عملية الترتيب والمحاكاة
start_button = Button(text="START SORT", color=color.azure, scale=(0.15, 0.05), position=(-0.7, 0.4))
start_button.on_click = lambda: Thread(target=visual_bubble_sort).start() # تشغيل المحاكاة في مسار منفصل لتجنب تجميد البرنامج

app.run()