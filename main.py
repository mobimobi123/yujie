"""
by tmyy 2726414223
by 摩比莫比 2978413695

"""

import pygame,sys,random,math

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 1200, 600
FPS = 60
TITLE = "带派不老铁"

WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLACK = (0, 0, 0)

try:
    pygame.mixer.music.load('music.mp3')
    pygame.mixer.music.set_volume(0.1)
    pygame.mixer.music.play(-1)
except:
    print("无法加载背景音乐")

try:
    dpblt_sound = pygame.mixer.Sound('dpblt.mp3')
    dpblt_sound.set_volume(1.0)
except:
    print("无法加载点击音效")
    class DummySound:
        def play(self): pass
        def set_volume(self, vol): pass
    dpblt_sound = DummySound()

def load_image(path, width=None, height=None):
    try:
        img = pygame.image.load(path)
        if width and height:
            img = pygame.transform.scale(img, (width, height))
        return img
    except:
        print(f"无法加载图像: {path}")
        if width and height:
            return pygame.Surface((width, height))
        return pygame.Surface((100, 100))

background = load_image('background.png', WIDTH, HEIGHT)
yujie_img = load_image('yujie1.png')
yujie2_img = load_image('yujie2.png')
text_image = load_image('text-image.png')
start_img = load_image('start.png')
bzy_img = load_image('bzy.png', 50, 50)
love_img = load_image('heart.png', 30, 30)

if love_img.get_width() == 100:
    love_img = pygame.Surface((30, 30), pygame.SRCALPHA)
    pygame.draw.polygon(love_img, RED, [(15, 0), (30, 15), (15, 30), (0, 15)])

# 初始化游戏窗口
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(TITLE)
clock = pygame.time.Clock()

# 尝试加载字体，失败则使用系统字体
try:
    font = pygame.font.Font('hywh85.ttf', 48)
except:
    print("无法加载指定字体，使用系统字体")
    font = pygame.font.SysFont(None, 48)

current_scene = 1
score = 0
max_score = 100
ejaculate = 10  #射精感

yujie_x = 100
yujie_y = HEIGHT - yujie2_img.get_height() if yujie2_img else HEIGHT - 100
yujie_width, yujie_height = yujie2_img.get_size() if yujie2_img else (100, 100)

# SM动画变量
yujie_jumping = False
yujie_jump_offset = 0
yujie_jump_speed = 4
yujie_jump_gravity = 0.2

yujie_interact_height = yujie_height * 2 // 3

# 开始游戏按钮
start_x = (WIDTH - start_img.get_width()) // 2 + 180 if start_img else WIDTH // 2 + 180
start_y = HEIGHT // 4 + (text_image.get_height() if text_image else 100)
start_width, start_height = start_img.get_size() if start_img else (200, 100)
start_rect = pygame.Rect(start_x, start_y, start_width, start_height)

# 物体实例列表
bzy_instances = []  # 巴掌印实例
love_instances = []  # 爱心实例

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if current_scene == 1:  # 开始菜单场景
                if start_rect.collidepoint(event.pos):
                    current_scene = 2
                    score = 0  # 重置分数
                    bzy_instances.clear()
                    love_instances.clear()
            elif current_scene == 2:  # 游戏场景
                # 计算角色当前位置和交互区域
                yujie_current_y = yujie_y + yujie_jump_offset
                interact_rect = pygame.Rect(
                    yujie_x,
                    yujie_current_y + yujie_interact_height,
                    yujie_width,
                    yujie_height - yujie_interact_height
                )
                
                # 检查是否打了屁股
                if interact_rect.collidepoint(event.pos):
                    mouse_x, mouse_y = event.pos
                    

                    bzy_rotation = random.randint(-90, 90)
                    bzy_instances.append({
                        'x': mouse_x,
                        'y': mouse_y,
                        'angle': bzy_rotation,
                        'jump_offset': 0,
                        'jumping': True,
                        'jump_phase': 'falling',
                        'jump_speed': 4,
                        'life': 1.0
                    })
                    
                    # 发情时间
                    for _ in range(random.randint(3, 6)):
                        love_x = mouse_x + random.randint(-30, 30)
                        love_y = mouse_y + random.randint(-50, -10)
                        love_instances.append({
                            'x': love_x,
                            'y': love_y,
                            'vx': random.uniform(-2, 2),
                            'vy': random.uniform(-8, -4),
                            'gravity': 0.2,
                            'rotation': random.randint(0, 360),
                            'rotate_speed': random.uniform(-5, 5),
                            'scale': random.uniform(0.8, 1.2),
                            'life': 1.0
                        })
                    
                    # 鹰角
                    dpblt_sound.play()
                    

                    score = min(score + 0.5, max_score)
                    yujie_jumping = True
                    yujie_jump_offset = 0
                    yujie_jump_phase = "falling"
                    yujie_jump_speed = 4
    

    if current_scene == 2:
        if yujie_jumping:
            if yujie_jump_phase == "falling":
                yujie_jump_offset += yujie_jump_speed
                yujie_jump_speed -= yujie_jump_gravity
                
                if yujie_jump_speed <= 0:
                    yujie_jump_phase = "rising"
                    
            elif yujie_jump_phase == "rising":
                yujie_jump_speed += yujie_jump_gravity
                yujie_jump_offset -= yujie_jump_speed
                
                if yujie_jump_offset <= 0:
                    yujie_jumping = False
                    yujie_jump_offset = 0
        
        #消肿
        for bzy in bzy_instances[:]:
            if bzy['jumping']:
                if bzy['jump_phase'] == "falling":
                    bzy['jump_offset'] += bzy['jump_speed']
                    bzy['jump_speed'] -= yujie_jump_gravity
                    
                    if bzy['jump_speed'] <= 0:
                        bzy['jump_phase'] = "rising"
                else:
                    bzy['jump_speed'] += yujie_jump_gravity
                    bzy['jump_offset'] -= bzy['jump_speed']
                    
                    if bzy['jump_offset'] <= 0:
                        bzy['jumping'] = False
            
            # 消肿
            bzy['life'] -= 0.01
            if bzy['life'] <= 0:
                bzy_instances.remove(bzy)
        
        # 更新
        for love in love_instances[:]:
            love['x'] += love['vx']
            love['y'] += love['vy']
            love['vy'] += love['gravity']

            love['rotation'] += love['rotate_speed']

            love['life'] -= 0.01
            if love['life'] <= 0:
                love_instances.remove(love)
    

    screen.blit(background, (0, 0))
    
    if current_scene == 1:
        if text_image:
            screen.blit(text_image, (start_x, HEIGHT // 4))
        if start_img:
            screen.blit(start_img, (start_x, start_y))
        if yujie_img:
            screen.blit(yujie_img, (yujie_x, yujie_y))
    
    elif current_scene == 2:  # 游戏场景
        # 显示分数
        score_text = font.render(f'好感: {score}/{max_score}', True, WHITE)
        screen.blit(score_text, (15, 15))
        
        # 绘制角色
        if yujie2_img:
            screen.blit(yujie2_img, (yujie_x, yujie_y + yujie_jump_offset))
        
        # 绘制巴掌印
        for bzy in bzy_instances:
            temp_surf = pygame.Surface(bzy_img.get_size(), pygame.SRCALPHA)
            temp_surf.fill((255, 255, 255, int(bzy['life'] * 255)))  # 设置透明度
            rotated_img = pygame.transform.rotate(bzy_img, bzy['angle'])
            rotated_img.blit(temp_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            
            rect = rotated_img.get_rect(center=(bzy['x'], bzy['y'] + bzy['jump_offset']))
            screen.blit(rotated_img, rect.topleft)
        
        # 绘制爱心
        for love in love_instances:
            temp_surf = pygame.Surface(love_img.get_size(), pygame.SRCALPHA)
            temp_surf.fill((255, 255, 255, int(love['life'] * 255)))  # 设置透明度
            
            scaled_img = pygame.transform.scale(love_img, 
                (int(love_img.get_width() * love['scale']), 
                 int(love_img.get_height() * love['scale'])))
            rotated_img = pygame.transform.rotate(scaled_img, love['rotation'])
            rotated_img.blit(temp_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            
            rect = rotated_img.get_rect(center=(love['x'], love['y']))
            screen.blit(rotated_img, rect.topleft)
    
    pygame.display.flip()
    clock.tick(FPS)

pygame.mixer.music.stop()
pygame.quit()
sys.exit()