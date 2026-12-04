main_board = [["1","2","3"], ["4","5","6"], ["7","8","9"]]

player1 = "X"
player2 = "O"
def print_board(board): 
    for i in range(len(board)): 
        print("  |  ".join(board[i]))
        if i == (len(board)-1): 
            break
        print("---+-----+----")

def add_position(position,board,player): 
    for i in range(len(board)):
        for j in range(len(board[i])): 
            if board[i][j] == str(position):
                if board[i][j] == player1 or board[i][j] == player2: 
                    print("Position Already Taken")
                else: 
                    board[i][j] = player
                break
            else: 
                continue
            
x_turn = True

while True: 
    print_board(main_board)
    if x_turn: 
        current_player = player1

    else: 
        current_player = player2

    try: 
        position = int(input(f"Player {current_player} choose a position(1-9): "))
        if 1>position>9: 
            print("ERROR: Invalid input")
            continue

    except ValueError: 
        print("Error: Invalid Input")

    add_position(position, main_board, current_player )

    if x_turn: 
        x_turn = False

    else: 
        x_turn = True
    
# check if the move is valid and square is free 

# place the mark 

# check for a win 

# switch players


