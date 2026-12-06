from rich.console import Console, Group
from rich.layout import Layout
from rich.panel import Panel
from rich.table import Table
from rich.align import Align
from rich.text import Text
from rich.columns import Columns
from rich.live import Live
from rich import box
from rich.control import Control


import os


class GameUI:
    def __init__(self):
        self.console = Console()
        self.layout = Layout()

        self.layout.split(
            Layout(name="score", size=3),
            Layout(name="table", ratio=1),
            Layout(name="player_cards", size=8)
        )


        self._config_suit = {
            "Diamonds": {"symbol": "♦", "color": "red"},
            "Hearts":   {"symbol": "♥", "color": "red"},
            "Spades":   {"symbol": "♠", "color": "white"},
            "Clubs":    {"symbol": "♣", "color": "white"}
        }

    def _limpar_terminal(self):
        ##> Win e Linux
        os.system('cls' if os.name == 'nt' else 'clear')
   

    

    def render(self, state):
        
        self.layout["score"].update(
           self._generate_score(state)
        )

        self.layout["table"].update(
             #played_cards, flip_card
            self.generate_table_panel(state["turns_wins"], state["played_data"],state["flip_card"]  )
        )

        if state['hand']:
            # Cria painéis visuais para cada carta
            cards_render = self.hand_panel(state['hand'])
            self.layout["player_cards"].update(
                cards_render
            )
        else:
            self.layout["player_cards"].update(Panel("Mão Vazia"))


        self._limpar_terminal()
        altura_terminal = self.console.size.height
        self.console.print(self.layout, height=altura_terminal - 2)

    def ask(self, prompt):
#        """Pede input de forma limpa, já fora do desenho do layout."""
        return self.console.input(f"[bold yellow] > {prompt}: [/]")
    


    def hand_panel(self, hand_list):

        if not hand_list:
              return Panel(Align.cente("[dim]Empty Hand[/]"), title="Your Hand", height=9)
        card_panels = [self._create_card_visual(card) for card in hand_list]

        cols = Columns(card_panels, align="center", expand=True)

        return Panel(
            cols,
            title=f"[bold yellow]Your Hand ({len(hand_list)})[/]", 
            border_style="yellow",
            padding=(1, 2)
        )

    def _create_card_visual(self, card_str, is_mini: bool = False):


        try:
            
            rank, suit_name = card_str.split(" ")
            # Fallback if suit not found
            suit_data = self._config_suit.get(suit_name, {"symbol": "?", "color": "white"})
        except ValueError:
            return Panel("Err")

        color = suit_data['color']
        symbol = suit_data['symbol']

        # Formatting text with Rich tags
        rank_txt = f"[bold {color}]{rank}[/]"
        symbol_txt = f"[bold {color}]{symbol}[/]"

        if is_mini:
            # Layout for the fixed Trump Card (Small)
            # Example: [ 4 ♦ ]
            content = f"{rank_txt} {symbol_txt}"
            return Panel(
                Align.center(content, vertical="middle"), 
                width=8, 
                height=3, 
                style="on black", 
                box=box.ROUNDED
            )
        else:
            # Layout for Playable Cards (Standard)
            # Top-left Rank, Center Big Symbol, Bottom-right Rank
            content = (
                f"{rank_txt}\n"
                f"[size=20]{symbol_txt}[/]\n"
                f"[right]{rank_txt}[/]"
            )
            return Panel(
                content, 
                width=10, 
                height=7, 
                style="on black", 
                box=box.ROUNDED
            )
    
    
    def generate_table_panel(self, turns_wins, played_data, flip_card):
            """
            (B) Panel with played cards (growing) and one fixed small Trump card.
        while len(p.hand) <= 2:
            """
            # Invisible grid to separate Played Cards (Left) from Trump Card (Right)
            grid = Table.grid(expand=True)
            grid.add_column(ratio=3, justify="center") # Played cards area
            grid.add_column(ratio=2, justify="right")  # Trump card area

            # 1. Prepare Played Cards (Growing)
            if played_data:
                visual_items = []
                for card_str, player_name in played_data:
                    card_panel = self._create_card_visual(card_str)
                    name_label = Align.center(Text(player_name, style="bold cyan"))
                    

                    item_group = Group(card_panel, name_label)
                    
                    visual_items.append(item_group)

                played_area = Columns(visual_items, align="center")
            else:
                played_area = Panel(
                    Align.center("[dim]Waiting for plays...[/]", vertical="middle"), 
                    box=box.MINIMAL, 
                    height=7
                )

            # 2. Prepare Trump Card (Fixed & Mini)
            trump_visual = self._create_card_visual(flip_card, is_mini=True)
        
            flip_area = Panel(
                trump_visual, 
                title="[b]Flip[/]", 
                border_style="bright_magenta", 
                box=box.SIMPLE
            )

            # Usamos uma Tabela Grid para alinhar Nome e Time perfeitamente
            info_table = Table.grid(padding=(0, 1))
            
            for name, team in turns_wins:
                # Adiciona linha: Nome em Negrito | Time mais apagado (dim)
                info_table.add_row(f"[bold white]{name}[/]", f"[dim cyan]{team}[/]")

            # Envolvemos a tabela num Painel para dar uma borda (opcional)
            info_panel = Panel(
                info_table,
                title="[i size=11]Ordem[/]", # Título menor
                border_style="dim",
                box=box.SIMPLE
            )

            # 3. O SEGREDO: Usar Group para empilhar verticalmente
            # O Group "cola" o flip_area em cima e o info_panel em baixo
            right_side_stack = Group(flip_area, info_panel)

            # 4. Adiciona na Grid Principal
            # Note que agora passamos o 'right_side_stack' em vez de apenas 'flip_area'
            grid.add_row(played_area, right_side_stack)

            return Panel(grid, title="Game Table", border_style="blue")        
         
    def _generate_score(self, state):
                table = Table.grid(expand=True)
                table.add_column(justify="left", ratio=1)
                table.add_column(justify="center", ratio=1)
                table.add_column(justify="right", ratio=1)
                if len(state["teams"]) > 0:
                    table.add_row(
                        f'[bold cyan]{ state["teams"][0].title }: {state["match_wins"].count(state["teams"][0].title)}[/]',
                        f'[bold yellow]: {state["teams"][0].points}  |  {state["teams"][1].points} [/]',
                        f'[bold magenta] {state["teams"][1].title }: {state["match_wins"].count(state["teams"][1].title)}[/]'
                    )
                return Panel(table, style="white on black", box=box.SIMPLE)
    


