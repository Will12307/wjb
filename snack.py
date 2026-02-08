import pygame
import random
import numpy as np

# 初始化Pygame
pygame.init()

# 游戏常量配置
WINDOW_SIZE = 600       # 窗口大小
BLOCK_SIZE = 20         # 方块尺寸（蛇/食物）
FPS = 12                # 帧率
# 颜色定义
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)     # 蛇身
RED = (255, 0, 0)       # 食物
WHITE = (255, 255, 255) # 文字

# 窗口与时钟
screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
pygame.display.set_caption("贪吃蛇")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 40)  # 修复字体初始化问题

# 贪吃蛇类（核心：NumPy数组存储蛇体）
class Snake:
    def __init__(self):
        # 初始化蛇体：3×2的NumPy数组 [[x0,y0], [x1,y1], [x2,y2]]，初始长度3
        self.body = np.array([
            [WINDOW_SIZE//2, WINDOW_SIZE//2],
            [WINDOW_SIZE//2 - BLOCK_SIZE, WINDOW_SIZE//2],
            [WINDOW_SIZE//2 - 2*BLOCK_SIZE, WINDOW_SIZE//2]
        ], dtype=int)  # 定int类型，避免坐标浮点
        self.direction = np.array([BLOCK_SIZE, 0])  # 初始方向：右（x+20，y不变）
        self.speed = FPS

    # 改变移动方向（防止反向走）
    def change_dir(self, new_dir):
        # 新方向与原方向非反向（如右≠左、上≠下）才生效
        if not np.all(new_dir == -self.direction):
            self.direction = new_dir

    # 蛇移动：返回新蛇头（用于碰撞检测）
    def move(self, is_eat):
        # 生成新蛇头：蛇头坐标 + 方向偏移
        new_head = self.body[0] + self.direction
        # 吃豆：不删尾，直接在头部插新头（数组长度+1）
        if is_eat:
            self.body = np.vstack([new_head, self.body])
        # 没吃豆：删尾，头部插新头（数组长度不变）
        else:
            self.body = np.vstack([new_head, self.body[:-1]])
        return new_head

    # 绘制蛇：遍历NumPy数组的每个坐标
    def draw(self):
        for (x, y) in self.body:
            pygame.draw.rect(screen, GREEN, (x, y, BLOCK_SIZE-1, BLOCK_SIZE-1))

    # 碰撞检测：撞边界/撞身体
    def is_collide(self, head):
        # 撞边界：x/y超出窗口范围
        if (head[0] < 0 or head[0] >= WINDOW_SIZE or
            head[1] < 0 or head[1] >= WINDOW_SIZE):
            return True
        # 撞身体：蛇头坐标在蛇体数组中（除自身外）
        if np.any(np.all(self.body[1:] == head, axis=1)):
            return True
        return False

# 食物类
class Food:
    def __init__(self):
        self.x = 0
        self.y = 0
        self.pos = np.array([0, 0])
        self.reset()  # 初始化随机位置

    # 重置食物位置（避免生成在蛇身上）
    def reset(self, snake_body=None):
        while True:
            # 生成与方块对齐的随机坐标
            self.x = random.randint(0, (WINDOW_SIZE-BLOCK_SIZE)//BLOCK_SIZE) * BLOCK_SIZE
            self.y = random.randint(0, (WINDOW_SIZE-BLOCK_SIZE)//BLOCK_SIZE) * BLOCK_SIZE
            self.pos = np.array([self.x, self.y], dtype=int)
            # 若食物不在蛇身上，退出循环
            if snake_body is None or not np.any(np.all(snake_body == self.pos, axis=1)):
                break

    # 绘制食物
    def draw(self):
        pygame.draw.rect(screen, RED, (self.x, self.y, BLOCK_SIZE-1, BLOCK_SIZE-1))

# 游戏主类
class Game:
    def __init__(self):
        self.snake = Snake()
        self.food = Food()
        self.score = 0
        self.running = True

    # 检测是否吃到食物：蛇头与食物坐标匹配
    def is_eat_food(self, head):
        return np.all(head == self.food.pos)

    # 绘制分数
    def draw_score(self):
        score_surf = font.render(f"Score: {self.score}", True, WHITE)
        screen.blit(score_surf, (10, 10))

    # 游戏结束界面
    def game_over(self):
        over_surf = font.render("Game Over! Press Q to quit", True, WHITE)
        screen.blit(over_surf, (WINDOW_SIZE//2 - 150, WINDOW_SIZE//2))
        pygame.display.update()
        # 等待退出指令
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN and event.key == pygame.K_q:
                self.running = False

    # 游戏主循环
    def run(self):
        while self.running:
            clock.tick(self.snake.speed)
            screen.fill(BLACK)

            # 事件处理
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                # 方向键控制
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        self.snake.change_dir(np.array([0, -BLOCK_SIZE]))
                    elif event.key == pygame.K_DOWN:
                        self.snake.change_dir(np.array([0, BLOCK_SIZE]))
                    elif event.key == pygame.K_LEFT:
                        self.snake.change_dir(np.array([-BLOCK_SIZE, 0]))
                    elif event.key == pygame.K_RIGHT:
                        self.snake.change_dir(np.array([BLOCK_SIZE, 0]))

            # 蛇移动：判断是否吃豆
            is_eat = self.is_eat_food(self.snake.body[0])
            new_head = self.snake.move(is_eat)

            # 吃豆逻辑：分数+1、重置食物位置、蛇速微提
            if is_eat:
                self.score += 1
                self.food.reset(self.snake.body)
                self.snake.speed = min(FPS + self.score//5, 20)  # 吃豆越多越快

            # 碰撞检测：游戏结束
            if self.snake.is_collide(new_head):
                self.game_over()

            # 绘制所有元素
            self.snake.draw()
            self.food.draw()
            self.draw_score()

            pygame.display.update()

        # 退出游戏
        pygame.quit()

# 启动游戏
if __name__ == "__main__":
    game = Game()
    game.run()