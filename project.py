import random
from faker import Faker
import sys
import json
from ui import GameUI
import time

class Deck:
    def __init__(self):
        self._turn = []
        self.original_deck = ["4 Diamonds", "4 Spades", "4 Hearts", "4 Clubs",
                      "5 Diamonds", "5 Spades", "5 Hearts", "5 Clubs",
                      "6 Diamonds", "6 Spades", "6 Hearts", "6 Clubs",
                      "7 Diamonds", "7 Spades", "7 Hearts", "7 Clubs",
                      "10 Diamonds", "10 Spades", "10 Hearts", "10 Clubs",
                      "Q Diamonds", "Q Spades", "Q Hearts", "Q Clubs",
                      "J Diamonds", "J Spades", "J Hearts", "J Clubs",
                      "K Diamonds", "K Spades", "K Hearts", "K Clubs",
                      "A Diamonds", "A Spades", "A Hearts", "A Clubs",
                      "2 Diamonds", "2 Spades", "2 Hearts", "2 Clubs",
                      "3 Diamonds", "3 Spades", "3 Hearts", "3 Clubs",
                      ]
        self._game_deck = self.original_deck.copy()
        self_actual_round = 0
        random.shuffle(self.game_deck)
        self._flip = self.game_deck.pop(0)
        self._joker = self.define_joker()
    def __str__(self):
        # self.__dict__ pega todos os atributos da classe automaticamente
        return json.dumps(self.__dict__, indent=4)

    @property
    def turn(self):
        return self._game_deck

    @property
    def game_deck(self):
        return self._game_deck

    @property
    def flip(self):
        return self._flip

    @property 
    def joker(self):
        return self._joker
    
    def reset_turn(self):
        self._turn = []
        return self._turn 

    def add_cast(self, cast):
        self._turn.append(cast)
        return self._turn

    def define_joker(self):

        match self._flip.split(" "):
            case ["7", _]: return "10"
            case ["10", _]: return "Q"
            case ["Q", _ ]: return "J"
            case ["J", _]: return "K"
            case ["K", _]: return "A"
            case ["A", _]: return "2"
            case [val, _]: return str(int(val) + 1)
            case _:  return "4"    

  
    def get_power(self, card):
        if card:
            c_num, c_suit = card.split(" ")
          
            if c_num == self._joker:
                match c_suit:
                    case "Clubs":
                        return 100
                    case "Hearts":
                        return 99
                    case "Spades":
                        return 98
                    case "Diamonds":
                        return 97
                    case _:
                        return 0
            else:
                return self.original_deck.index(card)
        else: 
            return 0
           

    def get_card_name(self, id):
        return self.original_deck[id]

class Player():
    def __init__(self, name, team):
        self._team_title = team
        self._name = name
        self._hand  = []

    def __str__(self):
        # self.__dict__ pega todos os atributos da classe automaticamente
        return json.dumps(self.__dict__, indent=4)

    @property
    def name(self):
        return self._name

    @property
    def team_title(self):
        return self._team_title


    @property
    def hand(self):
        return self._hand

    def add_card(self, card):
        if len(self._hand) <= 2:
            #print(len(self._hand))
            self._hand.append(card)
        else:
            #print(self._hand)
            pass

    def reset_hand(self):
        self._hand = []         
    ## A carta sera decidida pela funcao "best_option"
    # A ideia é jogar sempre a melhor carta da mão
    def throw_card(self, card):
        if card in self._hand:
            self._hand.remove(card)
            return card
        else:
            raise ValueError("The player don't have this card")

class Team():
    def __init__(self, title):
        self._title = title
        self._points = 0
        self._members = []

    def add_member(self, member_name):
        self._members.append(member_name)


    @property
    def members(self):
        return self._members

    @property
    def title(self):
        return self._title


    @property
    def points(self):
        return self._points

    def reset_point(self):
        self._points = 0


    def add_points(self, points):
        self._points += points


def Turn(players, game, state, game_ui):
    game_ui.render(state)
    time.sleep(0.3)
    
    for p in players:
        if p == players[0]:
            while True:
                try:
                    p_cast =  game_ui.ask(f"Selecione a Carta: {p.hand}")
                    cast = p.throw_card(p_cast)
                    game_ui.render(state)
                    time.sleep(0.3)
                    break
                except ValueError:
                    pass    
        else:
            cast = p.throw_card(random.choice(p.hand))
        
        
        t = (cast, p.team_title)
        state["played_data"].append(t)
        game_ui.render(state)
        time.sleep(0.5)
        
        
        
        play = {
            "player": p.name,
            "team": p.team_title,
            "card": cast,
            "power": int(game.get_power(cast))
        }
        #print("P: "+ p.name + " CAST: " + cast )
        game.add_cast(play)
        #### Se o power for grande, chamar truco para (50/50), e o proximo player (25-> aceitar, 50-Correr, 25-Trucar)
    
    state["hand"] = players[0].hand
    game_ui.render(state)
    time.sleep(1)
    
    winner = max(game._turn, key=lambda x: x["power"])

    state["turns_wins"].append((winner["player"], winner["team"]))
    game_ui.render(state)
    time.sleep(1)
    game.reset_turn()
    #print(f"==== TURN WINNER ==== \n {winner["player"]} \n========")
    return winner["team"]

def game_round(round_deck,  players, state, game_ui):
    game_ui.render(state)
    time.sleep(0.3)

    ## Entrega das Cartas
    for p in players:    
        if len(p.hand) != 0:
            p.reset_hand()
        while len(p.hand) <= 2:
            card = round_deck.game_deck.pop()
            p.add_card(card)
        
    
    state["hand"] = players[0].hand

    game_ui.render(state)
    time.sleep(0.3)

    # Turnos
    winner = ""
    winners = []
    for i in range(3):
        
        turn_winner = Turn(players, round_deck, state, game_ui)
        state["played_data"] = []
        
        if turn_winner in winners:
            winner = turn_winner
            
            return [winner, 3]
                       
        else:
            winners.append(turn_winner)
        
        game_ui.render(state)
        time.sleep(0.3)
def match_game(players, state, game_ui):
    team_a, team_b = state["teams"] 


    while (team_a.points <= 12) and (team_b.points <= 12):

        game_ui.render(state)
        time.sleep(0.3)

        if team_a.points == 12:
            state["message"] = f"The Team: {team_a.title}, clinched the match !!"
            return team_a.title
                
        elif team_b.points == 12:
            state["message"] = f"The Team: {team_b.title}, clinched the match 111!!"
            return team_b.title
        else: 
            game_ui.ask("Embaralhar Cartas")
            match_deck = Deck()
            state["flip_card"] = match_deck.flip
            state["message"] = f"==== NEW MATCH ==== \n==> FLIP [ {match_deck.flip} ] \n==> JOKER [ {match_deck.joker} ] "
            winner, points = game_round(match_deck, players, state, game_ui)
            
            state["turns_wins"] = []
            state["message"] = f"Fim do Round\n Winner {winner}"
            game_ui.ask("New Round")
            game_ui.render(state)
            time.sleep(0.3)

            ## FAZER TRUCO SYSTEM
            
            if winner == team_a.title:
                team_a.add_points(points)
            else:
                team_b.add_points(points)
             
            
def new_game(state, game_ui):
    fake = Faker()

    team_a, team_b = state["teams"] 

    P1 = Player(state["p_name"], team_a.title)
    P2 = Player(fake.name(), team_a.title)
    team_a.add_member(P1.name)
    team_a.add_member(P2.name)
    
    P3 = Player(fake.name(), team_b.title)
    P4 = Player(fake.name(), team_b.title)
    team_b.add_member(P3.name)
    team_b.add_member(P4.name)

    players = [P1, P2, P3, P4]


    
    winner = ""
    for i in range(3):
        

        if winner not in state["match_wins"]:
            winner = match_game(players, state, game_ui)

            team_b.reset_point()
            team_a.reset_point()  

            state["message"] = "Fim da Partida"
            state["match_wins"].append(winner)
            game_ui.render(state)
            time.sleep(0.1)
        else:
            continue
    
    
    state["message"] = f"{winner} Ganhou o Jogo"
 



def main():
    ## STATE 0
    state = {
        'stage': [1, "game", "match", "round", "turn"],
        'match_wins': [],
        'hand': [],
        'message': " Bem-vindo ao \n TRUCO.py",
        'game_active': False,
        'controls_text': "[ N ] Novo Jogo   |   [ S ] - Sair",
        'teams': [],
        'p_name': "",
        'flip_card': "",
        'played_data': [],
        'turns_wins' : []
    }
    
    game_ui = GameUI()

    try:           
        while True:
            game_ui.render(state)
            time.sleep(0.1)

            if state['game_active']:
                 
                action = game_ui.ask("Ação ([J]ogar, [C]orrer):")

                try:        
                    active_game = new_game(state, game_ui)
                            
                except  ValueError:
                    break            
                   
            else:
                action = game_ui.ask("Comando ([I]niciar, [Q]uit):")
                
                if action == "i":
                    
                    p_name = game_ui.ask("Digite seu Nick: ").strip().capitalize()
                    if str(p_name):
                        alfa = Team(f"{p_name}`s Team")
                        beta = Team("Enemy Team")
                        state["p_name"] = p_name
                        state["teams"].append(alfa)
                        state["teams"].append(beta)
                        state["game_active"] = True
        
                    else:
                        continue
               
                elif action == "q":
                    break


    except KeyboardInterrupt:
        pass
    finally:        
        #game_ui.stop_live() # Garante que o terminal volta ao normal
        print("Jogo Encerrado!")

    #new_game(alfa, beta)
    
    


    ### FAZER MELHOR DE 3
  

           

    

if __name__ == "__main__":
    main()
