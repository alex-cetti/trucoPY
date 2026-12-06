flip = "A Clubs"
j = "zap"
match flip.split(" "):
            case ["7", _]: j = "10"
            case ["10", _]: j = "Q"
            case ["Q", _ ]: j = "J"
            case ["J", _]: j = "K"
            case ["K", _]: j = "A"
            case ["A", _]: j = "2"
            case [val, _]: j = str(int(val) + 1)
        
print(j)