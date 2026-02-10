##------------------------------------------------------------------------------------------------------------
## G-Sudoku (Generate + GUI)
##------------------------------------------------------------------------------------------------------------
## 1. Sudoku Generate : using Valid Base Pattern
##  (1) 행과 열 무작위로 섞기 = suffle()
##      단 (0,1,2)(3,4,5)(6,7,8) 그룹으로 섞고 그룹내에서 섞기 -> 3x3 박스안에 중복되지 않음
##  (2) 1~9까지의 숫자를 무작위로 섞기 = nums[]
##  (3) 기본 스도쿠 패턴을 이용, 기본 패턴의 각각의 값에 대응되는 nums값으로 스도쿠 보드 생성 = pattern(row,col)
##      - 행과 열이 박스 단위로 그룹핑되어 있기 때문에, 결과적으로 패턴과 생성되는 보드가 3x3 박스 단위로 매핑되어 
##        행, 열, 3X3박스내에 중복되지 않는 숫자가 배치됨 
##      - 그룹핑 단위로 섞인 rows[]와 cols[] 값을 순서대로 가져와서 pattern(row,col) 함수를 호출하면
##        pattern(row,col) 함수는 기본 패턴에서 row와 col에 해당하는 값을 반환.
##        pattern(row,col) 함수에서 반환한 값(0~8)의 위치에 있는 nums[pattern(row,col)] 값을 스도쿠 보드에 적용
##------------------------------------------------------------------------------------------------------------
## 2. Sudoku GUI : using pygame (Based on sudoku_GUI_sample2.py)
##------------------------------------------------------------------------------------------------------------
## 2024.04.06   Greg. Lee
## 2024.04.08 : v1.0  - 선택 행, 열, 숫자 색상 표시, 게임기록 파일 저장 및 Ranking 표시 등
## 2024.04.10 : v1.1  - 기본 패턴을 sudoku_generate_v1.0(BackTracking)을 사용하여 만든 패턴으로 교체
## 2024.04.13 : v1.2  - 화면 변경이 있을때만 draw_board() 호출하도록 로직 수정 (timer때문에 1초에 1번은 기본 호출)
## 2024.04.17 : v1.3  - 숫자 AB가 다른 행/열에 BA로 존재해서 찍을 수 밖에 없는 경우가 없도록 remove_numbers() 수정
## 2024.06.09 : v1.4  - 스도쿠 생성을 BackTracking Algorism (Recursive function) 방식으로 변경
##                    - remove_numbers()를 숫자별 할당 만큼 지우는 것으로 변경 
## 2024.06.09 : v1.41 - Hard level 난이도 하향 조정 (향후 난이도도 랜덤으로 조정되도록 조정 검토)
## 2024.08.11 : v1.50 - Python logging 처리 적용- consol streaming, 일자별 log file 추가
## 2024.09.19 : v1.51 - 2~3개 숫자 중첩 문제 해결/안정화 remove_numbers_2() 수정
## 2026.02.02 : v1.52 - Debug (폴더(resource, sound 폴더) 및 파일(card 이미지, sound wav)이 없는 경우 Exception 처리)
##------------------------------------------------------------------------------------------------------------

#- pattern(row,col)
#  << Valid Base Pattern >>
#   0 1 2 | 3 4 5 | 6 7 8
#   3 4 5 | 6 7 8 | 0 1 2
#   6 7 8 | 0 1 2 | 3 4 5
#   - - - - - - - - - - - 
#   1 2 3 | 4 5 6 | 7 8 0 
#   4 5 6 | 7 8 0 | 1 2 3
#   7 8 0 | 1 2 3 | 4 5 6
#   - - - - - - - - - - - 
#   2 3 4 | 5 6 7 | 8 0 1
#   5 6 7 | 8 0 1 | 2 3 4
#   8 0 1 | 2 3 4 | 5 6 7 
#
#- shuffled rows, cols, nums example
# rows= [ 5, 3, 4, 8, 7, 6, 0, 1, 2 ] : grouping (0,1,2)(3,4,5)(6,7,8) for 3x3 Box
# cols= [ 7, 8, 6, 5, 3, 4, 0, 2, 1 ] : grouping (0,1,2)(3,4,5)(6,7,8) for 3x3 Box
# nums= [ 9, 3, 1, 8, 4, 2, 6, 7, 5 ]


#-- Python logging 처리
import sys
import logging
import logging.handlers

#- Get Arguments & Filename
# print(f'No of arguments={len(sys.argv)}')
# for i in range(len(sys.argv)):
#     print(f'[{i}]={sys.argv[i]}')

file_full_name = sys.argv[0]
file_dir = file_full_name[:file_full_name.rfind('\\')]
file_name = file_full_name[file_full_name.rfind('\\')+1 :]
file_root_name = file_name[: file_name.rfind('.')]
VERSION_INFO = file_root_name[file_root_name.find('_v')+2:]

#- create logger
logger = logging.getLogger(file_root_name)   # create Logger object

#- DEBUG / INFO / WARNING / ERROR / CRITICAL
logger.setLevel(logging.DEBUG)

#- StreamHandler : 로그 메시지를 console 등에 Stream 형태로 출력 (주로 Debug용)
#- FileHandler   : 로그 메시지를 파일에 저장 (로그 파일의 크기, 갯수 등을 제한할 수 있음)
#- HTTPHandler   : 로그 메시지를 HTTP request로 전송 (원격서버에 로그를 저장하거나, 로그 분석툴에 전달해주는 용도)
stream_handler = logging.StreamHandler()

#- %(asctime)s   : logging 시간을 출력. 기본적으로 'YYYY-MM-DD HH:MM:SS, sss' 형식으로 출력
#- %(name)s      : logger의 이름을 출력.
#- %(levelname)s : 로그 레벨을 출력. "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"
#- %(message)s   : 로그 메시지를 출력.
#- %(filename)s  : 소스 파일의 파일 이름을 출력.
#- %(funcName)s  : 로그 메시지가 발생한 함수 이름을 출력.
#- %(lineno)d    : 로그 메시지가 발생한 소스 코드의 라인 번호를 출력.
formatter = logging.Formatter("%(asctime)s | %(lineno)d %(funcName)s | %(levelname)s - %(message)s")
stream_handler.setFormatter(formatter)
stream_handler.setLevel(logging.INFO)   #- 기본 level {logger.setLevel(logging.DEBUG)} 보다 높은 경우만 적용됨.
logger.addHandler(stream_handler)

#- File Logging
# file_handler = logging.FileHandler(f'log/{file_root_name}.log', mode='a', encoding='utf-8')
# file_handler = logging.handlers.RotatingFileHandler(f'log/{file_root_name}.log', maxBytes=1024*7, backupCount=3, mode='a', encoding='utf-8')
import os
os.makedirs('./log', exist_ok=True)

try:
    file_handler = logging.handlers.TimedRotatingFileHandler(f'log/{file_root_name}.log', when='midnight', interval=1, backupCount=5, encoding='utf-8')
except Exception as e:
    print(f'\n({file_root_name}) Exception:', e, '\n')
    sys.exit()

formatter = logging.Formatter("%(asctime)s | %(lineno)d %(funcName)s | %(levelname)s - %(message)s")
file_handler.setFormatter(formatter)
file_handler.setLevel(logging.DEBUG)    #- 기본 level {logger.setLevel(logging.DEBUG)} 보다 높은 경우만 적용됨.
logger.addHandler(file_handler)

logger.info(f'---------- <<< {file_name} logging Start >>> ----------')
logger.info(f'No of arguments={len(sys.argv)}')
for i in range(len(sys.argv)):
    logger.info(f'argument[{i}]={sys.argv[i]}')
    
logger.debug(f'file_full_name={file_full_name}')
logger.debug(f'file_dir={file_dir}')
logger.debug(f'file_name={file_name}')
logger.debug(f'VERSION_INFO={VERSION_INFO}')


#=================================
# 1. Sudoku Generate Part
#=================================
import random

# VERSION_INFO = '1.4.1'

base  = 3
side  = base*base
retry_cnt = 0


#= Sudoku Generate : using Valid Base Pattern
def generate_solved_sudoku():
    #- pattern for a baseline valid solution
    def pattern(r,c):   return (base*(r%base)+r//base+c)%side

    #- randomize rows, columns and numbers (of valid base pattern)
    def shuffle(s):     return random.sample(s,len(s)) 
    
    rBase = range(base)     #- grouping (0,1,2) (3,4,5) (6,7,8) for 3x3 Box
    rows  = [ g*base + r for g in shuffle(rBase) for r in shuffle(rBase) ] 
    cols  = [ g*base + c for g in shuffle(rBase) for c in shuffle(rBase) ]
    nums  = shuffle(range(1,base*base+1))

    logger.debug(f'rows={rows}')
    logger.debug(f'cols={cols}')
    logger.debug(f'nums={nums}')

    #- produce board using randomized baseline pattern
    board = [ [nums[pattern(r,c)] for c in cols] for r in rows ]
    
    return board


#= Sudoku Generate : using BackTracking Algorism (Recursive function)
def generate_sudoku():
    board = [[0] * (base*base) for _ in range(base*base)]
    solve_sudoku(board)         
    return board

def solve_sudoku(board):
    global retry_cnt

    empty_cell = find_empty_cell(board)
    if not empty_cell:      #- 스도쿠가 모두 채워졌을 경우
        logger.debug(f'retry_cnt={retry_cnt}')
        return True  
    
    row, col = empty_cell

    # for num in range(1, base*base+1):
    for num in random.sample(range(1,base*base+1),base*base):
        if is_valid(board, row, col, num):
            board[row][col] = num
            logger.debug(f'OK [{row},{col}]={board[row][col]}')
            if solve_sudoku(board):
                return True
            
            board[row][col] = 0  # 백트래킹
            logger.debug(f'NG [{row},{col}] -> retry')
            retry_cnt += 1

    return False

def is_valid(board, row, col, num):
    #- 행에 중복된 숫자가 있는지 확인
    if num in board[row]:
        logger.debug(f'NG num({num}) dup in row({row})')
        return False
    
    #- 열에 중복된 숫자가 있는지 확인
    for i in range(base*base):
        if board[i][col] == num:
            logger.debug(f'NG num({num}) dup(col) in col[{i},{col}]')
            return False
    
    #- 3x3 박스에 중복된 숫자가 있는지 확인
    start_row, start_col = base * (row // base), base * (col // base)
    for i in range(start_row, start_row + base):
        for j in range(start_col, start_col + base):
            if board[i][j] == num:
                logger.debug(f'NG num({num}) dup in box[{i},{j}]')
                return False
    
    return True

def find_empty_cell(board):
    for i in range(base*base):
        for j in range(base*base):
            if board[i][j] == 0:
                return (i, j)
    return None



def print_sudoku(board, debug_flag):
    col_sum = [0] * (base*base)
    row_sum = 0

    for i in range(base*base):
        if i % base == 0 and i != 0:
            logger.debug('------+------+------')
        row_sum = 0
        temp_str = ''
        for j in range(base*base):
            if j % base == 0 and j != 0:
                temp_str += f'| '
            temp_str += f'{board[i][j]} '
            col_sum[j] += board[i][j]
            row_sum += board[i][j]
        if debug_flag:
            temp_str += f'   Debug> {row_sum}'
        logger.debug(temp_str)

    if debug_flag:
        temp_str = f'Debug>'
        for i in range(base*base):
            temp_str += f' {col_sum[i]}'
        logger.debug(temp_str)


#- Remove numbers from the solved Sudoku grid based on the difficulty level.
def remove_numbers(board, difficulty_level):
    num_to_remove_row = ()
    solved_sudoku = [row[:] for row in board]

    #- [easy]: 30 numbers removed, [medium](default): 40, [hard]: 50
    if difficulty_level == difficulty_easy:
        num_to_remove = 30
        num_to_remove_row = (5,1,4,2,3,4,3,4,4)
    elif difficulty_level == difficulty_hard:
        num_to_remove = 49
        num_to_remove_row = (9,8,6,5,5,5,4,4,3)
    else:   #- Medium
        num_to_remove = 40
        num_to_remove_row = (7,5,5,5,5,5,3,3,2)

    rows = random.sample(range(0,side),len(range(0,side))) 
    logger.debug(f'rows={rows}')

    i = 0
    remove_cnt = 0
    for row in rows:
        cols = random.sample(range(0,side),len(range(0,side))) 
        logger.debug(f'row={row}, cols={cols}')

        for j in range(num_to_remove_row[i]):
            if board[row][cols[j]] !=0:
                logger.debug(f'removed (r={row},c={cols[j]}, num={board[row][cols[j]]})')
                board[row][cols[j]] = 0
                remove_cnt += 1
        i += 1

        if remove_cnt >= num_to_remove:
            break

    for col in range(side):
        if col%base == 1 or col%base == 2:
            for i in range(base*2):
                for row in range(base*(i//base)+base,side):
                    if solved_sudoku[i][col] == solved_sudoku[row][col-1] \
                    and solved_sudoku[i][col-1] == solved_sudoku[row][col] \
                    and board[i][col] == 0 and board[row][col-1] == 0 \
                    and board[i][col-1] == 0 and board[row][col] == 0:
                        board[row][col] = solved_sudoku[row][col]
                        logger.debug(f'({i},{col-1})={solved_sudoku[i][col-1]},({i},{col})={solved_sudoku[i][col]}, ({row},{col-1})={solved_sudoku[row][col-1]},({row},{col})={solved_sudoku[row][col]} -> Restore(UnDelete):({row},{col})={solved_sudoku[row][col]}')

        if col%base == 2:
            for i in range(base*2):
                for row in range(base*(i//base)+base,side):
                    if solved_sudoku[i][col] == solved_sudoku[row][col-2] \
                    and solved_sudoku[i][col-2] == solved_sudoku[row][col] \
                    and board[i][col] == 0 and board[row][col-2] == 0 \
                    and board[i][col-2] == 0 and board[row][col] == 0:
                        board[row][col] = solved_sudoku[row][col]
                        logger.debug(f'({i},{col-2})={solved_sudoku[i][col-2]},({i},{col})={solved_sudoku[i][col]}, ({row},{col-2})={solved_sudoku[row][col-2]},({row},{col})={solved_sudoku[row][col]} -> Restore(UnDelete):({row},{col})={solved_sudoku[row][col]}')

    for row in range(side):
        if row%base == 1 or row%base == 2:
            for i in range(base*2):
                for col in range(base*(i//base)+base,side):
                    if solved_sudoku[row][i] == solved_sudoku[row-1][col] \
                    and solved_sudoku[row-1][i] == solved_sudoku[row][col] \
                    and board[row][i] == 0 and board[row-1][col] == 0 \
                    and board[row-1][i] == 0 and board[row][col] == 0:
                        board[row][col] = solved_sudoku[row][col]
                        logger.debug(f'({row-1},{i})={solved_sudoku[row-1][i]},({row},{i})={solved_sudoku[row][i]}, ({row-1},{col})={solved_sudoku[row-1][col]},({row},{col})={solved_sudoku[row][col]} -> Restore(UnDelete):({row},{col})={solved_sudoku[row][col]}')
        if row%base == 2:
            for i in range(base*2):
                for col in range(base*(i//base)+base,side):
                    if solved_sudoku[row][i] == solved_sudoku[row-2][col] \
                    and solved_sudoku[row-2][i] == solved_sudoku[row][col] \
                    and board[row][i] == 0 and board[row-2][col] == 0 \
                    and board[row-2][i] == 0 and board[row][col] == 0:
                        board[row][col] = solved_sudoku[row][col]
                        logger.debug(f'({row-2},{i})={solved_sudoku[row-2][i]},({row},{i})={solved_sudoku[row][i]}, ({row-2},{col})={solved_sudoku[row-2][col]},({row},{col})={solved_sudoku[row][col]} -> Restore(UnDelete):({row},{col})={solved_sudoku[row][col]}')


#- Remove numbers from the solved Sudoku grid based on the difficulty level.
def remove_numbers_2(board, difficulty_level):
    num_to_remove_nums = ()
    solved_sudoku = [row[:] for row in board]

    #- [easy]: 30 numbers removed, [medium](default): 40, [hard]: 50
    if difficulty_level == difficulty_easy:
        num_to_remove = 30
        num_to_remove_nums = (5,1,4,2,3,4,3,4,4)
    elif difficulty_level == difficulty_hard:
        num_to_remove = 50
        # num_to_remove_nums = (9,8,6,5,5,5,5,4,3)
        num_to_remove_nums = (8,7,7,6,5,5,5,4,3)
    else:   #- Medium
        num_to_remove = 40
        num_to_remove_nums = (7,7,6,4,3,5,3,3,2)

    remove_max_from_num = list(num_to_remove_nums)
    random.shuffle(remove_max_from_num)
    logger.debug(f'remove_max_from_num={remove_max_from_num}')

    remove_cnt = 0
    remove_cnt_from_num = [0 for _ in range(side)]
    logger.debug(f'remove_cnt_from_num={remove_cnt_from_num}')

    for i in range(1, side+1):
        rows = random.sample(range(0,side),len(range(0,side))) 
        logger.debug(f'rows={rows}')
        for row in rows:
            for j in range(side):
                if board[row][j] == i:
                    if remove_cnt_from_num[i-1] < remove_max_from_num[i-1]:
                        logger.debug(f'removed (r={row},c={j}, num={i}), remove_cnt={remove_cnt_from_num[i-1]+1}/{remove_max_from_num[i-1]}')
                        board[row][j] = 0
                        remove_cnt += 1
                        remove_cnt_from_num[i-1] += 1

            if remove_cnt >= num_to_remove:
                break

    for col in range(side):
        if col%base == 0 or col%base == 1:
            for i in range(base*2):
                for row in range(base*(i//base)+base,side):
                    #- AB = BA
                    #  A : solved_sudoku[i][col]    =   solved_sudoku[row][col+1]
                    #  B : solved_sudoku[i][col+1]  =   solved_sudoku[row][col]
                    #- AB = CA = BC
                    #  A : solved_sudoku[i][col]    =   solved_sudoku[row][col+1]
                    #  B : solved_sudoku[i][col+1]  =   x
                    #  C : solved_sudoku[row][col]  =   y
                    if (solved_sudoku[i][col] == solved_sudoku[row][col+1]) \
                    and (board[i][col] == 0 and board[row][col+1] == 0 and board[i][col+1] == 0 and board[row][col] == 0):
                        if solved_sudoku[i][col+1] == solved_sudoku[row][col]:
                            board[row][col+1] = solved_sudoku[row][col+1]
                            logger.debug(f'1-1: ({i},{col})={solved_sudoku[i][col]},({i},{col+1})={solved_sudoku[i][col+1]}, ({row},{col})={solved_sudoku[row][col]},({row},{col+1})={solved_sudoku[row][col+1]} -> Restore(UnDelete):({row},{col+1})={solved_sudoku[row][col+1]}')
                        else:   #- solved_sudoku[row][col] -> c
                            b = solved_sudoku[i][col+1]
                            c = solved_sudoku[row][col]
                            for j in range(side):
                                if (solved_sudoku[j][col] == b and solved_sudoku[j][col+1] == c) \
                                and (board[j][col] == 0 and board[j][col+1] == 0):
                                    board[j][col+1] = solved_sudoku[j][col+1]
                                    logger.debug(f'1-2: ({i},{col})={solved_sudoku[i][col]},({i},{col+1})={solved_sudoku[i][col+1]}, ({row},{col})={solved_sudoku[row][col]},({row},{col+1})={solved_sudoku[row][col+1]}, ({j},{col})={solved_sudoku[j][col]},({j},{col+1})={solved_sudoku[j][col+1]} -> Restore(UnDelete):({j},{col+1})={solved_sudoku[j][col+1]}')
                                    break
                    if col%base == 0:
                        if (solved_sudoku[i][col] == solved_sudoku[row][col+2]) \
                        and (board[i][col] == 0 and board[row][col+2] == 0 and board[i][col+2] == 0 and board[row][col] == 0):
                            if solved_sudoku[i][col+2] == solved_sudoku[row][col]:
                                board[row][col+2] = solved_sudoku[row][col+2]
                                logger.debug(f'1-3: ({i},{col})={solved_sudoku[i][col]},({i},{col+2})={solved_sudoku[i][col+2]}, ({row},{col})={solved_sudoku[row][col]},({row},{col+2})={solved_sudoku[row][col+2]} -> Restore(UnDelete):({row},{col+2})={solved_sudoku[row][col+2]}')
                            else:   #- solved_sudoku[row][col] -> c
                                b = solved_sudoku[i][col+2]
                                c = solved_sudoku[row][col]
                                for j in range(side):
                                    if (solved_sudoku[j][col] == b and solved_sudoku[j][col+2] == c) \
                                    and (board[j][col] == 0 and board[j][col+2] == 0):
                                        board[j][col+2] = solved_sudoku[j][col+2]
                                        logger.debug(f'1-4: ({i},{col})={solved_sudoku[i][col]},({i},{col+2})={solved_sudoku[i][col+2]}, ({row},{col})={solved_sudoku[row][col]},({row},{col+2})={solved_sudoku[row][col+2]}, ({j},{col})={solved_sudoku[j][col]},({j},{col+2})={solved_sudoku[j][col+2]} -> Restore(UnDelete):({j},{col+2})={solved_sudoku[j][col+2]}')
                                        break
    
    for row in range(side):
        if row%base == 0 or row%base == 1:
            for i in range(base*2):
                for col in range(base*(i//base)+base,side):
                    if (solved_sudoku[row][i] == solved_sudoku[row+1][col]) \
                    and (board[row][i] == 0 and board[row+1][col] == 0 and board[row+1][i] == 0 and board[row][col] == 0):
                        if solved_sudoku[row+1][i] == solved_sudoku[row][col]:
                            board[row+1][col] = solved_sudoku[row+1][col]
                            logger.debug(f'2-1: ({row},{i})={solved_sudoku[row][i]},({row+1},{i})={solved_sudoku[row+1][i]}, ({row},{col})={solved_sudoku[row][col]},({row+1},{col})={solved_sudoku[row+1][col]} -> Restore(UnDelete):({row+1},{col})={solved_sudoku[row+1][col]}')
                        else:
                            b = solved_sudoku[row+1][i]
                            c = solved_sudoku[row][col]
                            for j in range(side):
                                if (solved_sudoku[row][j] == b and solved_sudoku[row+1][j] == c) \
                                and (board[row][j] == 0 and board[row+1][j] == 0):
                                    board[row+1][j] = solved_sudoku[row+1][j]
                                    logger.debug(f'2-2: ({row},{i})={solved_sudoku[row][i]},({row+1},{i})={solved_sudoku[row+1][i]}, ({row},{col})={solved_sudoku[row][col]},({row+1},{col})={solved_sudoku[row+1][col]}, ({row},{j})={solved_sudoku[row][j]},({row+1},{j})={solved_sudoku[row+1][j]} -> Restore(UnDelete):({row+1},{j})={solved_sudoku[row+1][j]}')
                                    break
                    if row%base == 0:
                        if (solved_sudoku[row][i] == solved_sudoku[row+2][col]) \
                        and (board[row][i] == 0 and board[row+2][col] == 0 and board[row+2][i] == 0 and board[row][col] == 0):
                            if solved_sudoku[row+2][i] == solved_sudoku[row][col]:
                                board[row+2][col] = solved_sudoku[row+2][col]
                                logger.debug(f'2-3: ({row},{i})={solved_sudoku[row][i]},({row+2},{i})={solved_sudoku[row+2][i]}, ({row},{col})={solved_sudoku[row][col]},({row+2},{col})={solved_sudoku[row+2][col]} -> Restore(UnDelete):({row+2},{col})={solved_sudoku[row+2][col]}')
                            else:
                                b = solved_sudoku[row+2][i]
                                c = solved_sudoku[row][col]
                                for j in range(side):
                                    if (solved_sudoku[row][j] == b and solved_sudoku[row+2][j] == c) \
                                    and (board[row][j] == 0 and board[row+2][j] == 0):
                                        board[row+2][j] = solved_sudoku[row+2][j]
                                        logger.debug(f'2-4: ({row},{i})={solved_sudoku[row][i]},({row+2},{i})={solved_sudoku[row+2][i]}, ({row},{col})={solved_sudoku[row][col]},({row+2},{col})={solved_sudoku[row+2][col]}, ({row},{j})={solved_sudoku[row][j]},({row+2},{j})={solved_sudoku[row+2][j]} -> Restore(UnDelete):({row+2},{j})={solved_sudoku[row+2][j]}')
                                        break



#=================================
# 2. Sudoku GUI Part
#=================================
import pygame
import sys
import time

max_error_cnt = 3
timeout = 550

difficulty_easy = 1
difficulty_medium = 2
difficulty_hard = 3

bottom_msg_info = 1
bottom_msg_warning = 2
bottom_msg_error = 3

PIXEL = 60
MARGIN = 10

#- 색상 정의
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
GRAY_DARK = (70, 70, 70)
BLUE_BRIGHT = (225, 225, 255)
BLUE_MEDIUM_BRIGHT = (180, 180, 255)
BLUE_MEDIUM = (0, 0, 255)
BLUE_DARK = (0, 0, 150)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)


#- 초기화 함수
def initialize():
    pygame.init()
    screen = pygame.display.set_mode((PIXEL*side + MARGIN*2, PIXEL*(side+2) + MARGIN*2))
    pygame.display.set_caption('  G-Sudoku  (version={})'.format(VERSION_INFO))
    try:
        img = pygame.image.load('resource/sudoku_icon0.png')
        pygame.display.set_icon(img)
    except Exception as e:
        logger.error(f'pygame.image.load(\'resource/sudoku_icon0.png\') Exception : {e} !!!')
    return screen


#- 난이도 선택 화면 그리기 함수
def draw_accept_difficulty(screen):
    select_difficulty = difficulty_medium
    timeout = 10
    end_flag = False

    start_time = time.time()

    screen.fill(GRAY)

    x_start = MARGIN*2
    x_end = side*PIXEL - MARGIN
    y_end = PIXEL - MARGIN

    while True:
        wait_time = time.time() - start_time
        wait_time = int(wait_time)

        y_start = MARGIN + (PIXEL+MARGIN)
        msg = 'Select Difficulty... ({})'.format(format(timeout-wait_time, '02d'))
        font = pygame.font.SysFont('Consolas', 30)
        pygame.draw.rect(screen, GRAY, (x_start, y_start, x_end, y_end))
        text = font.render(msg, True, BLACK)
        text_rect = text.get_rect(center=(x_start + x_end//2, y_start + y_end//2))
        screen.blit(text, text_rect)

        for i in range(1, 4):
            y_start = MARGIN + (i+1)*(PIXEL+MARGIN)
            if i == 1:   button_msg = 'Easy'
            elif i == 2: button_msg = 'Medium'
            elif i == 3: button_msg = 'Hard'
            if i == select_difficulty:
                font = pygame.font.SysFont('Arial Black', 26)
                pygame.draw.rect(screen, BLUE_DARK, (x_start, y_start, x_end, y_end))
                text = font.render(button_msg, True, YELLOW)
            else:
                font = pygame.font.SysFont('Arial', 28)
                pygame.draw.rect(screen, GRAY_DARK, (x_start, y_start, x_end, y_end))
                text = font.render(button_msg, True, WHITE)
            text_rect = text.get_rect(center=(x_start + x_end//2, y_start + y_end//2))
            screen.blit(text, text_rect)

        pygame.display.flip()   #- 화면 전체 업데이트

        if int(wait_time) >= timeout or end_flag:
            logger.debug(f'select difficulty={select_difficulty}')
            time.sleep(0.5)
            return select_difficulty

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                logger.info(f'{file_name} logging End')
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                x, y = pygame.mouse.get_pos()
                if x >= x_start and x <= (x_start+x_end):
                    for i in range(1, 4):
                        y_start = MARGIN + (i+1)*(PIXEL+MARGIN)
                        if y >= y_start and y <= (y_start+y_end):
                            select_difficulty = i
                            end_flag = True
                            break
                            # return i


#- 종료 화면 그리기 함수 (게임 기록, Ranking Top 10 표시 : csv파일 이용)
def draw_ranking(screen, difficulty_level, game_time, success_flag):
    import csv
    import datetime

    #- file 저장
    f_list = []
    record_datetime = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    f_list.append(record_datetime)
    f_list.append(difficulty_level)
    f_list.append(game_time)
    if success_flag:
        f_list.append('S')
        logger.info(f'Game Complete !!! csv file write {f_list}')
    else:               
        f_list.append('F')
        logger.info(f'Game Fail !!! csv file write {f_list}')

    with open('./resource/G-sudoku.csv', 'a', newline='') as f:
        wt = csv.writer(f)  #- 파일만 생성
        wt.writerow(f_list)

    #- 기록 출력
    if difficulty_level == difficulty_easy:         difficulty_str = 'Easy'
    elif difficulty_level == difficulty_medium:     difficulty_str = 'Medium'
    elif difficulty_level == difficulty_hard:       difficulty_str = 'Hard'
    w_record = 'Level= {}, Game Times={}:{}'.format(difficulty_str, \
                                                               format(game_time//60, '02d'), format(game_time%60, '02d'))

    screen.fill(GRAY)
    x_start = MARGIN*2
    x_end = side*PIXEL - MARGIN
    y_start = PIXEL
    y_end = PIXEL - MARGIN

    font = pygame.font.SysFont('Arial Black', 26)
    pygame.draw.rect(screen, GRAY_DARK, (x_start, y_start, x_end, y_end))
    text = font.render(w_record, True, WHITE)
    text_rect = text.get_rect(center=(x_start + x_end//2, y_start + y_end//2))
    screen.blit(text, text_rect)

    #- Top 10 출력
    #- Where: difficulty_level
    #- Order By: game_time
    r_record_list = []
    with open('./resource/G-sudoku.csv','r') as f:
        reader = csv.reader(f)
        # next(reader)    #- header skip
        for r_record in reader:
            if int(r_record[1]) == difficulty_level and r_record[3] == 'S':
                r_record_list.append(r_record)
    
    def sort_key(s_list):  return int(s_list[2]), s_list[0]
    
    r_record_list.sort(key=sort_key, reverse=False) 

    len_cnt = len(r_record_list)
    if len_cnt > 10:    len_cnt = 10
    y_end = PIXEL / 2
    game_rank = 0

    for i in range(len_cnt):
        y_start = (PIXEL+MARGIN*3) + (i+1)*(PIXEL-MARGIN*2)
        pygame.draw.rect(screen, GRAY, (x_start, y_start, x_end, y_end))
        rank_str = '[Ranking {}]  Game Times={}:{}    Date={}'.format(format(i+1,'2d'), 
                            format(int(r_record_list[i][2])//60, '02d'), format(int(r_record_list[i][2])%60, '02d'),
                            r_record_list[i][0])
        font = pygame.font.SysFont('Arial', 20)
        if success_flag and record_datetime == r_record_list[i][0] \
                        and difficulty_level == int(r_record_list[i][1]) \
                        and game_time == int(r_record_list[i][2]):
            game_rank = i + 1
            text = font.render(rank_str, True, BLUE_DARK)
        else:
            text = font.render(rank_str, True, BLACK)
        text_rect = text.get_rect(center=(x_start + x_end//2, y_start + y_end//2))
        screen.blit(text, text_rect)

    if game_rank > 0:
        w_record = 'Congratulation !!!   Ranking Top {}'.format(game_rank)
        logger.info(f'Top {game_rank} Rank')
    else:
        w_record = 'You are NOT in Ranking Top 10.   Try Again~'
        if success_flag:    logger.info(f'No Rank in Top 10')

    y_start = (PIXEL+MARGIN*3) + (13)*(PIXEL-MARGIN*2)
    y_end = PIXEL - MARGIN
    font = pygame.font.SysFont('Arial', 24)
    pygame.draw.rect(screen, GRAY_DARK, (x_start, y_start, x_end, y_end))
    text = font.render(w_record, True, YELLOW)
    text_rect = text.get_rect(center=(x_start + x_end//2, y_start + y_end//2))
    screen.blit(text, text_rect)
    pygame.display.flip()   #- 화면 전체 업데이트

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                logger.info(f'{file_name} logging End')
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                logger.info(f'{file_name} logging End')
                pygame.quit()
                sys.exit()


#- 보드 그리기 함수
def draw_board(screen, selected_row, selected_col, selected_number, 
               top_status_msg, bottom_msg_type, bottom_msg, 
               solved_sudoku, unsolved_sudoku_puzzle, solving_sudoku_puzzle):
    # print('Debug> draw_board()')
    #- Top Status Bar
    x_start = MARGIN
    x_end = side*PIXEL
    y_start = MARGIN
    y_end = PIXEL - MARGIN
    pygame.draw.rect(screen, GRAY_DARK, (x_start, y_start, x_end, y_end), 2)
    font = pygame.font.SysFont('Consolas', 20)
    text = font.render(str(top_status_msg).encode(), True, BLACK)
    text_rect = text.get_rect(center=(x_start + x_end//2, y_start + y_end//2))
    screen.blit(text, text_rect)

    #- Bottom Mesage Bar
    x_start = MARGIN
    x_end = side*PIXEL
    y_start = MARGIN + (side+1)*PIXEL + MARGIN
    y_end = PIXEL - MARGIN
    pygame.draw.rect(screen, BLACK, (x_start, y_start, x_end, y_end), 3)
    font = pygame.font.SysFont('Arial', 24)
    text = font.render(str(bottom_msg).encode(), True, BLUE_DARK)
    if bottom_msg_type == bottom_msg_warning:
        text = font.render(str(bottom_msg).encode(), True, YELLOW)
    elif bottom_msg_type == bottom_msg_error:
        text = font.render(str(bottom_msg).encode(), True, RED)
    text_rect = text.get_rect(center=(x_start + x_end//2, y_start + y_end//2))
    screen.blit(text, text_rect)

    for i in range(side):
        #- 가로선 긋기
        x_start = MARGIN
        x_end = MARGIN + side*PIXEL
        y = MARGIN + (i+1)*PIXEL
        if i % base == 0:
            pygame.draw.line(screen, BLACK, (x_start-3, y), (x_end+2, y), 7) #- 외곽선 두께로 인해 보정치(-3,+2) 적용
        else:
            pygame.draw.line(screen, BLACK, (x_start, y), (x_end, y), 3)

        for j in range(side):
            #- 세로선 긋기
            x = MARGIN + j*PIXEL
            y_start = MARGIN + (i+1)*PIXEL
            y_end = MARGIN + (i+1)*PIXEL+PIXEL
            if j % base == 0:
                pygame.draw.line(screen, BLACK, (x, y_start), (x, y_end), 7)
            else:
                pygame.draw.line(screen, BLACK, (x, y_start), (x, y_end), 3)

            #- Background Color
            bg_color = WHITE
            if selected_row != None and selected_col != None:
                if selected_row >= 0 and selected_row < side and selected_col >= 0 and selected_col < side:
                    if i == selected_row or j == selected_col:          bg_color = BLUE_BRIGHT
                    if solving_sudoku_puzzle[i][j] == selected_number:  bg_color = BLUE_MEDIUM_BRIGHT
            pygame.draw.rect(screen, bg_color, (x, y_start, PIXEL, PIXEL))

            #- Text Color
            t_color = GRAY_DARK
            if unsolved_sudoku_puzzle[i][j] == 0:   #- 입력 가능 영역
                if solving_sudoku_puzzle[i][j] == solved_sudoku[i][j]:  t_color = BLUE_MEDIUM   #- 정답
                else:                                                   t_color = RED           #- 오답
            if solving_sudoku_puzzle[i][j] != 0:    #- 숫자값이 있으면
                font = pygame.font.SysFont('Arial', 30)
                text = font.render(str(solving_sudoku_puzzle[i][j]), True, t_color)
                text_rect = text.get_rect(center=(x + PIXEL//2, y_start + PIXEL//2))
                screen.blit(text, text_rect)

        #- 세로선(마지막) 긋기
        x = MARGIN + side*PIXEL
        y_start = MARGIN + (i+1)*PIXEL
        y_end = MARGIN + (i+1)*PIXEL+PIXEL
        pygame.draw.line(screen, BLACK, (x, y_start), (x, y_end), 5)

    #- 가로선(마지막) 긋기
    x_start = MARGIN
    x_end = MARGIN + side*PIXEL
    y = MARGIN + (side+1)*PIXEL
    pygame.draw.line(screen, BLACK, (x_start-3, y), (x_end+2, y), 5) #- 외곽선 두께로 인해 보정치(-3,+2) 적용



##
## Main Code
##
def main():
    #- Generate a solved Sudoku board
    # solved_sudoku = generate_solved_sudoku()
    solved_sudoku = generate_sudoku()

    #- Print the solved Sudoku board
    print_sudoku(solved_sudoku, True)

    screen = initialize()
    clock = pygame.time.Clock()

    #- Setting difficulty
    difficulty_level = draw_accept_difficulty(screen)

    #- Create a copy of the solved board
    unsolved_sudoku_puzzle = [row[:] for row in solved_sudoku]

    #- Remove numbers to create a puzzle
    # remove_numbers(unsolved_sudoku_puzzle, difficulty_level)
    remove_numbers_2(unsolved_sudoku_puzzle, difficulty_level)

    #- Print the unsolved Sudoku puzzle (the generated puzzle)
    print_sudoku(unsolved_sudoku_puzzle, False)
    #
    # for i in range(side):
    #     print(unsolved_sudoku_puzzle[i])

    solving_sudoku_puzzle = [row[:] for row in unsolved_sudoku_puzzle]


    selected_cell = None
    row, col = None, None
    selected_number = None
    correct_cnt = 0
    error_cnt = 0
    start_time = time.time()
    bottom_msg_type = bottom_msg_info
    bottom_msg = ''
    end_flag = False
    success_flag = False
    refresh_board_flag = True

    if difficulty_level == difficulty_easy:         difficulty_str = 'Easy'
    elif difficulty_level == difficulty_medium:     difficulty_str = 'Medium'
    elif difficulty_level == difficulty_hard:       difficulty_str = 'Hard'

    game_time_old = 0


    while True:
        game_time = time.time() - start_time
        game_time = int(game_time)
        if game_time != game_time_old:
            refresh_board_flag = True
            game_time_old = game_time

        #- 게임 종료 확인
        if error_cnt >= max_error_cnt and not end_flag:
            end_flag = True
            refresh_board_flag = True
            bottom_msg_type = bottom_msg_error
            bottom_msg = 'Game Over !!!'
            logger.info(f'Game Over !!! (error_cnt={error_cnt})')
            try:
                soundObj = pygame.mixer.Sound('./sound/bad.wav')
                soundObj.play()
            except Exception as e:
                logger.error(f'pygame.mixer.Sound(\'./sound/bad.wav\') Exception : {e} !!!')
        elif int(game_time) >= timeout and not end_flag:
            end_flag = True
            refresh_board_flag = True
            bottom_msg_type = bottom_msg_error
            bottom_msg = 'Times Over !!!'
            logger.info(f'Times Over !!! (timeout={timeout})')
            try:
                soundObj = pygame.mixer.Sound('./sound/bad.wav')
                soundObj.play()
            except Exception as e:
                logger.error(f'pygame.mixer.Sound(\'./sound/bad.wav\') Exception : {e} !!!')
        elif not end_flag:
            correct_cnt = 0
            for i in range(side):
                for j in range(side):
                    if solving_sudoku_puzzle[i][j] == solved_sudoku[i][j]:
                        correct_cnt += 1
            if correct_cnt == side*side and not end_flag:
                end_flag = True
                refresh_board_flag = True
                success_flag = True
                bottom_msg_type = bottom_msg_info
                bottom_msg = 'You Got the Perfect Sudoku Board !!!'
                try:
                    soundObj = pygame.mixer.Sound('./sound/good.wav')
                    soundObj.play()
                except Exception as e:
                    logger.error(f'pygame.mixer.Sound(\'./sound/good.wav\') Exception : {e} !!!')

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                logger.info(f'{file_name} logging End')
                pygame.quit()
                sys.exit()
            elif end_flag:
                selected_cell = None
            elif event.type == pygame.MOUSEBUTTONDOWN:
                refresh_board_flag = True
                x, y = pygame.mouse.get_pos()
                selected_cell = (y-PIXEL-MARGIN)//PIXEL, (x-MARGIN)//PIXEL
                row = selected_cell[0]
                col = selected_cell[1]
                logger.debug(f'MouseButtonDown (row={row},col={col})')
                if row < 0 or row >= side or col < 0 or col >= side:
                    selected_cell = None
                elif unsolved_sudoku_puzzle[row][col] != 0: #- 미리 채워진 셀(선택 불가 영역)
                    selected_number = unsolved_sudoku_puzzle[row][col]
                    selected_cell = None
                elif solving_sudoku_puzzle[row][col] != 0:  #- 값을 입력했던 셀
                    selected_number = solving_sudoku_puzzle[row][col]
                elif solving_sudoku_puzzle[row][col] == 0:  #- 값을 입력 안한 셀
                    selected_number = None
                #--- 해당 숫자의 갯수 bottom에 표시
                if selected_number:
                    count_selected_number = 0
                    for i in range(side):
                        for j in range(side):
                            if solving_sudoku_puzzle[i][j] == selected_number:
                                count_selected_number += 1
                    bottom_msg_type = bottom_msg_info
                    bottom_msg = '({} = {} Left)'.format(selected_number, side-count_selected_number)
                else:
                    bottom_msg = ''
            elif event.type == pygame.KEYDOWN and event.key in [pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN]:
                refresh_board_flag = True
                if row != None and col != None:
                    if row >= 0 and row < side and col >= 0 and col < side:
                        if   event.key == pygame.K_LEFT:  col -= 1
                        elif event.key == pygame.K_RIGHT: col += 1
                        elif event.key == pygame.K_UP:    row -= 1
                        elif event.key == pygame.K_DOWN:  row += 1
                        if row < 0: row = 0
                        elif row >= side: row = side-1
                        if col < 0: col = 0
                        elif col >= side: col = side-1
                        selected_cell = row, col
                        logger.debug(f'Arrow Key Down (event.key={event.key}) -> (row={row},col={col})')
                        if unsolved_sudoku_puzzle[row][col] != 0:   #- 미리 채워진 셀(선택 불가 영역)
                            selected_number = unsolved_sudoku_puzzle[row][col]
                            selected_cell = None
                        elif solving_sudoku_puzzle[row][col] != 0:   #- 값을 입력했던 셀
                            selected_number = solving_sudoku_puzzle[row][col]
                        elif solving_sudoku_puzzle[row][col] == 0:   #- 값을 입력 안한 셀
                            selected_number = None
                        #--- 해당 숫자의 갯수 bottom에 표시
                        if selected_number:
                            count_selected_number = 0
                            for i in range(side):
                                for j in range(side):
                                    if solving_sudoku_puzzle[i][j] == selected_number:
                                        count_selected_number += 1
                            bottom_msg_type = bottom_msg_info
                            bottom_msg = '({} = {} Left)'.format(selected_number, side-count_selected_number)
                        else:
                            bottom_msg = ''
            elif event.type == pygame.KEYDOWN and selected_cell:
                refresh_board_flag = True
                logger.debug(f'select_cell and Key Down (event.key={event.key})')
                if event.key == pygame.K_BACKSPACE or event.key == pygame.K_ESCAPE:
                    logger.debug(f'BackSpace or Escape -> Remove Number({solving_sudoku_puzzle[row][col]})')
                    solving_sudoku_puzzle[row][col] = 0
                    bottom_msg = ''
                elif event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, 
                                   pygame.K_6, pygame.K_7, pygame.K_8, pygame.K_9,
                                   pygame.K_KP1, pygame.K_KP2, pygame.K_KP3, pygame.K_KP4, pygame.K_KP5,
                                   pygame.K_KP6, pygame.K_KP7, pygame.K_KP8, pygame.K_KP9]:
                    solving_sudoku_puzzle[row][col] = int(event.unicode)
                    selected_number = solving_sudoku_puzzle[row][col]
                    if solving_sudoku_puzzle[row][col] != solved_sudoku[row][col]:
                        error_cnt += 1
                        bottom_msg_type = bottom_msg_error
                        bottom_msg = 'Invalid Number !!!'
                        logger.debug(f'Invalid Number !!! ({solving_sudoku_puzzle[row][col]})')
                        try:
                            soundObj = pygame.mixer.Sound('./sound/bad.wav')
                            soundObj.play()
                        except Exception as e:
                            logger.error(f'pygame.mixer.Sound(\'./sound/bad.wav\') Exception : {e} !!!')
                    else:
                        #--- 해당 숫자의 갯수 bottom에 표시
                        count_selected_number = 0
                        for i in range(side):
                            for j in range(side):
                                if solving_sudoku_puzzle[i][j] == selected_number:
                                    count_selected_number += 1
                        bottom_msg_type = bottom_msg_info
                        bottom_msg = 'Correct !!! ({} = {} Left)'.format(selected_number, side-count_selected_number)
                        logger.debug(f'Correct !!! ({selected_number} = {side-count_selected_number} Left)')

        if refresh_board_flag:
            top_status_msg = 'Level={}   Remain={}   Error={}/{}   time={}:{}'.format(difficulty_str, 
                            side*side-correct_cnt, error_cnt, max_error_cnt, format(game_time//60, '1d'), format(game_time%60, '02d'))
            screen.fill(GRAY)
            draw_board(screen, row, col, selected_number, 
                       top_status_msg, bottom_msg_type, bottom_msg, 
                       solved_sudoku, unsolved_sudoku_puzzle, solving_sudoku_puzzle)

            if row != None and col != None:
                if row >= 0 and row < side and col >= 0 and col < side:
                    x = MARGIN + col*PIXEL
                    y = MARGIN + (row+1)*PIXEL
                    if selected_cell:
                        pygame.draw.rect(screen, BLUE_MEDIUM, (x, y, PIXEL, PIXEL), 5)
                    else:
                        pygame.draw.rect(screen, GRAY_DARK, (x, y, PIXEL, PIXEL), 5)

            pygame.display.flip()   #- 화면 전체 업데이트
            clock.tick(30)          #- fps(frame per second) 설정 (10/30/60- 값이 크면 화면 부드럽게 출력되나 CPU부하 커짐)
            refresh_board_flag = False

            if end_flag:
                time.sleep(2)
                draw_ranking(screen, difficulty_level, game_time, success_flag)
            


if __name__ == "__main__":
    main()
    

