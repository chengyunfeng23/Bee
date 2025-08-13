import pygame
import random
import sys
import math
import time

# 初始化pygame
pygame.init()

# 屏幕设置
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("蜜蜂采花粉模拟 (带奖励机制)")

# 颜色定义
BACKGROUND = (230, 255, 230)  # 浅绿色背景
BEE_COLOR = (255, 215, 0)     # 蜜蜂黄色
BLACK = (0, 0, 0)             # 黑色
FLOWER_COLOR = (255, 105, 97)  # 有花粉的花（粉红色）
FLOWER_EMPTY_COLOR = (180, 180, 180)  # 无花粉的花（灰色）
STEM_COLOR = (34, 139, 34)    # 花茎绿色
REWARD_COLOR = (0, 255, 0)    # 奖励文字颜色

class Flower:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = random.randint(15, 25)
        self.has_pollen = random.choice([True, False])
        self.stem_height = self.radius * 2
        self.pollen_regen_time = 10  # 10秒再生
        self.last_pollen_taken = None
        
    def draw(self, surface):
        # 绘制花茎
        pygame.draw.line(surface, STEM_COLOR, 
                        (self.x, self.y), (self.x, self.y + self.stem_height), 3)
        
        # 绘制花瓣
        flower_color = FLOWER_COLOR if self.has_pollen else FLOWER_EMPTY_COLOR
        for i in range(6):
            angle = i * math.pi / 3
            petal_x = self.x + math.cos(angle) * self.radius * 0.7
            petal_y = self.y + math.sin(angle) * self.radius * 0.7
            pygame.draw.ellipse(surface, flower_color,
                               (petal_x - self.radius//2, 
                                petal_y - self.radius//4, 
                                self.radius, self.radius//2))
        
        # 绘制花心
        center_color = (255, 218, 185) if self.has_pollen else (150, 150, 150)
        pygame.draw.circle(surface, center_color, 
                          (int(self.x), int(self.y)), self.radius//3)
                          
    def check_regeneration(self):
        if not self.has_pollen and self.last_pollen_taken:
            current_time = time.time()
            if current_time - self.last_pollen_taken >= self.pollen_regen_time:
                self.has_pollen = True
                self.last_pollen_taken = None

class Bee:
    def __init__(self):
        # 位置和移动参数
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        self.speed = 2.0
        self.direction_x = random.uniform(-1, 1)
        self.direction_y = random.uniform(-1, 1)
        self.size = 15
        
        # 学习相关参数
        self.total_reward = 0  # 总奖励
        self.recent_rewards = []  # 最近奖励记录
        self.learning_rate = 0.1  # 学习率
        self.exploration_rate = 0.3  # 探索概率（30%随机移动）
        
        # 目标检测
        self.target_flower = None
        self.detection_range = 150
        self.last_target_distance = None  # 上一帧与目标的距离
        
    def get_reward(self, flowers):
        """计算当前步骤的奖励"""
        reward = -0.1  # 基础惩罚（鼓励高效行动）
        
        # 1. 检测是否采集到花粉
        for flower in flowers:
            if flower.has_pollen:
                dist = math.hypot(flower.x - self.x, flower.y - self.y)
                if dist < self.size + flower.radius:
                    reward += 10  # 采集花粉的大额奖励
                    flower.has_pollen = False
                    flower.last_pollen_taken = time.time()
                    return reward
        
        # 2. 向有花粉的花移动时的奖励
        if self.target_flower and self.target_flower.has_pollen:
            current_distance = math.hypot(
                self.target_flower.x - self.x, 
                self.target_flower.y - self.y
            )
            
            # 如果距离目标更近了，给予小奖励
            if self.last_target_distance and current_distance < self.last_target_distance:
                reward += 0.5
            # 如果远离目标，给予惩罚
            elif self.last_target_distance and current_distance > self.last_target_distance:
                reward -= 0.3
                
            self.last_target_distance = current_distance
        
        # 3. 碰撞边界惩罚
        if self.x <= self.size or self.x >= WIDTH - self.size or \
           self.y <= self.size or self.y >= HEIGHT - self.size:
            reward -= 2
        
        return reward
    
    def find_target_flower(self, flowers):
        """寻找最佳目标花（优先最近的有花粉的花）"""
        best_flower = None
        min_distance = float('inf')
        
        for flower in flowers:
            if flower.has_pollen:
                distance = math.hypot(flower.x - self.x, flower.y - self.y)
                # 优先选择探测范围内且最近的花
                if distance < self.detection_range and distance < min_distance:
                    min_distance = distance
                    best_flower = flower
        
        return best_flower
    
    def move(self, flowers):
        # 获取当前步骤奖励
        step_reward = self.get_reward(flowers)
        self.total_reward += step_reward
        self.recent_rewards.append(step_reward)
        if len(self.recent_rewards) > 100:  # 只保留最近100步的奖励
            self.recent_rewards.pop(0)
        
        # 更新目标
        if not self.target_flower or not self.target_flower.has_pollen:
            self.target_flower = self.find_target_flower(flowers)
            self.last_target_distance = None
        
        # 移动决策（结合探索和利用）
        if random.random() < self.exploration_rate:
            # 随机探索：偶尔随机改变方向
            self.direction_x += random.uniform(-0.3, 0.3)
            self.direction_y += random.uniform(-0.3, 0.3)
        elif self.target_flower:
            # 目标导向：向目标移动（受奖励机制影响）
            dx = self.target_flower.x - self.x
            dy = self.target_flower.y - self.y
            distance = math.hypot(dx, dy)
            
            if distance > 0:
                # 基础方向指向目标
                self.direction_x = dx / distance
                self.direction_y = dy / distance
                
                # 根据最近奖励调整行为：奖励越高，移动越直接
                avg_recent = sum(self.recent_rewards) / len(self.recent_rewards) if self.recent_rewards else 0
                randomness = max(0.1, 0.5 - avg_recent * 0.1)  # 奖励越高，随机性越小
                self.direction_x += random.uniform(-randomness, randomness)
                self.direction_y += random.uniform(-randomness, randomness)
        
        # 归一化方向向量
        norm = math.hypot(self.direction_x, self.direction_y)
        if norm > 0:
            self.direction_x /= norm
            self.direction_y /= norm
        
        # 执行移动
        self.x += self.speed * self.direction_x
        self.y += self.speed * self.direction_y
        
        # 边界反弹
        if self.x <= self.size:
            self.x = self.size
            self.direction_x = abs(self.direction_x)
        elif self.x >= WIDTH - self.size:
            self.x = WIDTH - self.size
            self.direction_x = -abs(self.direction_x)
            
        if self.y <= self.size:
            self.y = self.size
            self.direction_y = abs(self.direction_y)
        elif self.y >= HEIGHT - self.size:
            self.y = HEIGHT - self.size
            self.direction_y = -abs(self.direction_y)
    
    def draw(self, surface):
        # 绘制蜜蜂身体
        pygame.draw.ellipse(surface, BEE_COLOR, 
                           (self.x - self.size, self.y - self.size//2, 
                            self.size*2, self.size))
        
        # 绘制条纹
        stripe_width = self.size // 4
        for i in range(3):
            pos = self.x - self.size + (i+1)*(self.size*2)//4
            pygame.draw.rect(surface, BLACK, 
                           (pos, self.y - self.size//2, stripe_width, self.size))
        
        # 绘制翅膀
        pygame.draw.ellipse(surface, (200, 255, 255), 
                           (self.x - self.size//2, self.y - self.size, 
                            self.size, self.size), 2)
        
        # 绘制眼睛
        eye_size = self.size // 5
        pygame.draw.circle(surface, BLACK, 
                          (int(self.x + self.size//2), int(self.y)), eye_size)

def create_flowers(count):
    flowers = []
    for _ in range(count):
        while True:
            x = random.randint(50, WIDTH - 50)
            y = random.randint(50, HEIGHT - 100)
            flower = Flower(x, y)
            
            # 避免重叠
            overlap = False
            for existing in flowers:
                if math.hypot(x - existing.x, y - existing.y) < flower.radius + existing.radius + 20:
                    overlap = True
                    break
            if not overlap:
                flowers.append(flower)
                break
    return flowers

def main():
    clock = pygame.time.Clock()
    bee = Bee()
    flowers = create_flowers(10)
    start_time = time.time()
    font = pygame.font.SysFont(None, 24)
    reward_text_timer = 0  # 奖励文字显示计时器
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        
        # 检查花粉再生
        for flower in flowers:
            flower.check_regeneration()
        
        # 蜜蜂移动（包含奖励计算）
        bee.move(flowers)
        
        # 清屏
        screen.fill(BACKGROUND)
        
        # 绘制花朵
        for flower in flowers:
            flower.draw(screen)
        
        # 绘制蜜蜂
        bee.draw(screen)
        
        # 显示信息
        pollen_count = sum(1 for f in flowers if f.has_pollen)
        screen.blit(font.render(f"有花粉的花: {pollen_count}/10", True, BLACK), (10, 10))
        screen.blit(font.render(f"总奖励: {int(bee.total_reward)}", True, REWARD_COLOR), (10, 40))
        screen.blit(font.render(f"探索率: {bee.exploration_rate:.2f}", True, BLACK), (10, 70))
        
        # 显示最近奖励（如果有）
        if reward_text_timer > 0:
            reward_text_timer -= 1
            recent_reward = bee.recent_rewards[-1] if bee.recent_rewards else 0
            if recent_reward != -0.1:  # 只显示非基础奖励
                color = REWARD_COLOR if recent_reward > 0 else (255, 0, 0)
                text = font.render(f"奖励: {recent_reward:.1f}", True, color)
                screen.blit(text, (bee.x + 20, bee.y - 10))
        else:
            reward_text_timer = 30  # 每30帧检查一次是否显示奖励
        
        # 更新显示
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
