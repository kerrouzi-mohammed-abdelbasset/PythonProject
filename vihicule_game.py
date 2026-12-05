
import pygame
from pygame.locals import *
from  OpenGL.GL import *
from OpenGL.GLU import *
import random

NEON_BLUE = (0.0, 0.8, 1.0)
NEON_RED = (1.0, 0.2, 0.2)
NEON_PINK = (1.0, 0.0, 1.0)
WHITE = (1.0, 1.0, 1.0)
DARK_BG = (0.05, 0.05, 0.08)

vertices = ((1,-1,-1), (1,1,-1), (-1,1,-1), (-1,-1,-1),
             (1,-1,1), (1,1,1), (-1,-1,1), (-1,1,1))
edges = (
    (0,1), (1,2), (2,3), (3,0),
    (4,5), (5,6), (6,7), (7,4),
    (0,4), (1,5), (2,6), (3,7))
surfaces = ((0,1,2,3), (3,2,7,6), (6,7,5,4), 
            (4,5,1,0), (1,5,7,2), (4,0,3,6))

def draw_cube(solid_color, edge_color, scale_xyz):
    """دالة ترسم مكعباً بأسطح داكنة وحواف نيون مضيئة"""
    glPushMatrix()
    glScalef(*scale_xyz)
    
    # 1. رسم الأسطح الصلبة
    glBegin(GL_QUADS)
    glColor3fv(solid_color)
    for surface in surfaces:
        for vertex in surface:
            glVertex3fv(vertices[vertex])
    glEnd()
    
    # 2. رسم الحواف المضيئة (Neon Effect)
    glLineWidth(2.5)
    glBegin(GL_LINES)
    glColor3fv(edge_color)
    for edge in edges:
        for vertex in edge:
            glVertex3fv(vertices[vertex])
    glEnd()
    
    glPopMatrix()

def main():
    pygame.init()
    display = (800, 600)
    # تهيئة شاشة تدعم العرض ثلاثي الأبعاد
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Neon Racer 3D - Score: 0")

    # إعداد الكاميرا المنظورية
    gluPerspective(60, (display[0]/display[1]), 0.1, 200.0)
    # وضع الكاميرا خلف اللاعب ورفعها قليلاً
    glTranslatef(0, -4, -20) 

    clock = pygame.time.Clock()

    # --- المتغيرات الأساسية (نفس منطق الكود الخاص بك) ---
    lane = 1
    lanes = [-6, 0, 6] # تم توسيع المسافات لتناسب الـ 3D
    player_x = lanes[lane]
    speed = 60
    score = 0
    
    traffic = []
    buildings = []
    road_lines = []

    # التوليد الأولي للمباني وخطوط الطريق
    for i in range(15):
        z_pos = -i * 15
        # مباني اليمين
        buildings.append({'x': 14, 'z': z_pos, 'h': random.uniform(8, 20), 'color': NEON_PINK})
        # مباني اليسار
        buildings.append({'x': -14, 'z': z_pos, 'h': random.uniform(8, 20), 'color': NEON_BLUE})
        # خطوط الطريق
        road_lines.append({'z': z_pos})

    move_delay = 0
    spawn_timer = 0
    running = True
    
    while running:
        dt = clock.tick(60) / 1000.0 # التحديث بناءً على الزمن (Delta Time) لحركة سلسة

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # --- التقاط الإدخال ---
        keys = pygame.key.get_pressed()
        if move_delay <= 0:
            if keys[pygame.K_LEFT] and lane > 0:
                lane -= 1
                move_delay = 0.2 # منع القفز السريع
            if keys[pygame.K_RIGHT] and lane < 2:
                lane += 1
                move_delay = 0.2
        else:
            move_delay -= dt

        # انتقال رياضي ناعم لسيارة اللاعب بين المسارات
        player_x += (lanes[lane] - player_x) * 10 * dt

        # --- نظام المرور (Traffic) ---
        if random.random() < 0.03: # احتمالية التوليد في كل إطار
            spawn_lane = random.choice([0, 1, 2])
            # التأكد من عدم تداخل السيارات الجديدة
            if not any(car['z'] < -130 for car in traffic if car['x'] == lanes[spawn_lane]):
                traffic.append({'x': lanes[spawn_lane], 'z': -150})

        # --- مسح الشاشة وبدء الرسم ---
        glClearColor(*DARK_BG, 1)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glEnable(GL_DEPTH_TEST) # تفعيل العمق لكي تغطي الأشكال بعضها بشكل صحيح

        # 1. رسم الطريق الأساسي
        glPushMatrix()
        glTranslatef(0, -1, -70)
        draw_cube((0.08, 0.08, 0.1), (0.2, 0.2, 0.3), (12, 0.1, 100))
        glPopMatrix()

        # 2. تحريك ورسم المباني
        for b in buildings:
            b['z'] += speed * dt
            # إذا تجاوز المبنى الكاميرا، أعده إلى الخلف وقم بتغيير طوله عشوائياً
            if b['z'] > 10:
                b['z'] -= 220
                b['h'] = random.uniform(8, 25)
            
            glPushMatrix()
            glTranslatef(b['x'], b['h']/2 - 1, b['z'])
            draw_cube((0.02, 0.02, 0.04), b['color'], (3, b['h']/2, 3))
            glPopMatrix()

        # 3. تحريك ورسم خطوط الطريق
        for r in road_lines:
            r['z'] += speed * dt
            if r['z'] > 10:
                r['z'] -= 220
            
            # الخط الأيسر
            glPushMatrix()
            glTranslatef(-3, -0.9, r['z'])
            draw_cube(WHITE, WHITE, (0.1, 0.1, 3))
            glPopMatrix()
            # الخط الأيمن
            glPushMatrix()
            glTranslatef(3, -0.9, r['z'])
            draw_cube(WHITE, WHITE, (0.1, 0.1, 3))
            glPopMatrix()
            # 4. تحريك ورسم سيارات المرور + التحقق من الاصطدام
        for car in traffic[:]:
            car['z'] += (speed * 0.6) * dt # السيارات تتحرك بسرعة أقل لكي تتجاوزها
            
            # التحقق من الاصطدام رياضياً (محور X ومحور Z)
            if abs(car['x'] - player_x) < 2.5 and abs(car['z'] - (-10)) < 4.0:
                print(f"CRASH! Final Score: {score}")
                running = False
            
            # احتساب النقاط عند التجاوز بنجاح
            if car['z'] > 5:
                traffic.remove(car)
                score += 10
                # تحديث النقاط في عنوان النافذة لتجنب تعقيد تحويل النصوص في OpenGL
                pygame.display.set_caption(f"Neon Racer 3D - Score: {score} | Speed: {int(speed)}")
                if score > 0 and score % 100 == 0:
                    speed += 10
            else:
                glPushMatrix()
                glTranslatef(car['x'], 0.5, car['z'])
                # سيارة المرور باللون الأحمر
                draw_cube((0.15, 0.0, 0.0), NEON_RED, (1.8, 1, 3))
                glPopMatrix()

        # 5. رسم سيارة اللاعب
        glPushMatrix()
        # اللاعب ثابت في عمق z=-10، ويتحرك فقط على الـ X
        glTranslatef(player_x, 0.5, -10)
        # سيارة اللاعب باللون الأزرق
        draw_cube((0.0, 0.1, 0.2), NEON_BLUE, (1.8, 1, 3.5))
        glPopMatrix()

        # تحديث الشاشة
        pygame.display.flip()
    pygame.quit()
if __name__ == '__main__':
    main()