"""
Rock Paper Scissors Game - Round Based
Python Project demonstrating:
- Control Structures (if-else, loops)
- Data Structures (lists, dictionaries)
- Functions (regular, lambda, callback)
- Functional Programming (map, filter, reduce)
- GUI with wxPython
- File handling for game history
"""

import wx
import random
import functools
from datetime import datetime

class RoundSelectionDialog(wx.Dialog):
    """Dialog to select number of rounds"""
    def __init__(self, parent):
        super().__init__(parent, title='Select Game Mode', size=(350, 200))
        panel = wx.Panel(self)  
        sizer = wx.BoxSizer(wx.VERTICAL)
        
        title = wx.StaticText(panel, label='Choose Number of Rounds')
        title.SetFont(wx.Font(14, wx.DEFAULT, wx.NORMAL, wx.BOLD))
        sizer.Add(title, 0, wx.ALL | wx.CENTER, 15)
        
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        for rounds in [3, 5]:
            btn = wx.Button(panel, label=f'{rounds} Rounds', size=(120, 60))
            btn.SetFont(wx.Font(12, wx.DEFAULT, wx.NORMAL, wx.BOLD))
            btn.Bind(wx.EVT_BUTTON, lambda e, r=rounds: self.EndModal(r))
            btn_sizer.Add(btn, 0, wx.ALL, 10)
        
        sizer.Add(btn_sizer, 0, wx.ALL | wx.CENTER, 10)
        panel.SetSizer(sizer)
        self.Centre()


class RockPaperScissorsGame(wx.Frame):
    def __init__(self):
        super().__init__(None, title='Rock Paper Scissors', size=(800, 750))
        
        # Game configuration using dictionaries (data structures)
        self.config = {
            'choices': ['Rock', 'Paper', 'Scissors'],
            'emojis': {'Rock': '✊', 'Paper': '✋', 'Scissors': '✌️'},
            'wins': {'Rock': 'Scissors', 'Paper': 'Rock', 'Scissors': 'Paper'},
            'colors': {'player': (0, 100, 255), 'computer': (255, 0, 0), 
                      'draw': (100, 100, 100), 'win': (0, 150, 0), 'loss': (200, 0, 0)}
        }
        
        # Game state
        self.state = {
            'scores': {'player': 0, 'computer': 0},
            'rounds': {'total': 0, 'current': 0},
            'history': {'rounds': [], 'matches': []},
            'active': False
        }
        
        self.init_ui()
        self.Centre()
        self.Show()
        self.select_rounds()
    
    def init_ui(self):
        """Initialize UI with compact design"""
        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)
        
        # Title
        title = wx.StaticText(panel, label='🎮 Rock Paper Scissors 🎮', style=wx.ALIGN_CENTER)
        title.SetFont(wx.Font(24, wx.DEFAULT, wx.NORMAL, wx.BOLD))
        sizer.Add(title, 0, wx.ALL | wx.CENTER, 15)
        
        # Round display
        self.round_label = wx.StaticText(panel, label='Round: 0/0', style=wx.ALIGN_CENTER)
        self.round_label.SetFont(wx.Font(16, wx.DEFAULT, wx.NORMAL, wx.BOLD))
        self.round_label.SetForegroundColour(wx.Colour(255, 100, 0))
        sizer.Add(self.round_label, 0, wx.ALL | wx.CENTER, 5)
        
        # Scoreboard
        sizer.Add(self.create_scoreboard(panel), 0, wx.ALL | wx.EXPAND, 10)
        
        # Choice buttons using map (functional programming)
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.buttons = list(map(lambda c: self.create_button(panel, c), self.config['choices']))
        list(map(lambda b: btn_sizer.Add(b, 1, wx.ALL | wx.EXPAND, 10), self.buttons))
        sizer.Add(btn_sizer, 0, wx.ALL | wx.EXPAND, 10)
        
        # Result display
        self.result_text = wx.StaticText(panel, label='Select rounds!', style=wx.ALIGN_CENTER)
        self.result_text.SetFont(wx.Font(18, wx.DEFAULT, wx.NORMAL, wx.BOLD))
        sizer.Add(self.result_text, 0, wx.ALL | wx.CENTER, 10)
        
        # Choice displays
        choices_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.player_choice = self.create_choice_display(panel, choices_sizer, "Your Choice")
        self.computer_choice = self.create_choice_display(panel, choices_sizer, "Computer's Choice")
        sizer.Add(choices_sizer, 0, wx.ALL | wx.EXPAND, 10)
        
        # Control buttons
        controls = [
            ('🎮 New Game', self.on_new_game),
            ('📊 History', self.on_view_history),
            ('💾 Save', self.on_save)
        ]
        ctrl_sizer = wx.BoxSizer(wx.HORIZONTAL)
        for label, callback in controls:
            btn = wx.Button(panel, label=label)
            btn.Bind(wx.EVT_BUTTON, callback)
            ctrl_sizer.Add(btn, 0, wx.ALL, 5)
        sizer.Add(ctrl_sizer, 0, wx.ALL | wx.CENTER, 10)
        
        # History display
        history_box = wx.StaticBoxSizer(wx.VERTICAL, panel, "Current Game Rounds")
        self.history_text = wx.TextCtrl(panel, style=wx.TE_MULTILINE | wx.TE_READONLY, size=(-1, 120))
        history_box.Add(self.history_text, 1, wx.ALL | wx.EXPAND, 5)
        sizer.Add(history_box, 1, wx.ALL | wx.EXPAND, 10)
        
        panel.SetSizer(sizer)
        self.set_buttons_enabled(False)
    
    def create_scoreboard(self, panel):
        """Create scoreboard using functional approach"""
        box = wx.StaticBoxSizer(wx.HORIZONTAL, panel, "🏆 Match Score")
        
        # Player score
        player_sizer = wx.BoxSizer(wx.VERTICAL)
        player_label = wx.StaticText(panel, label='You')
        player_sizer.Add(player_label, 0, wx.ALL | wx.CENTER, 5)
        self.player_score = wx.StaticText(panel, label='0')
        self.player_score.SetFont(wx.Font(28, wx.DEFAULT, wx.NORMAL, wx.BOLD))
        self.player_score.SetForegroundColour(wx.Colour(*self.config['colors']['player']))
        player_sizer.Add(self.player_score, 0, wx.ALL | wx.CENTER, 5)
        box.Add(player_sizer, 1, wx.ALL | wx.CENTER, 10)
        
        # VS label
        vs_label = wx.StaticText(panel, label='VS')
        vs_label.SetFont(wx.Font(20, wx.DEFAULT, wx.NORMAL, wx.BOLD))
        box.Add(vs_label, 0, wx.ALL | wx.CENTER, 10)
        
        # Computer score
        computer_sizer = wx.BoxSizer(wx.VERTICAL)
        computer_label = wx.StaticText(panel, label='Computer')
        computer_sizer.Add(computer_label, 0, wx.ALL | wx.CENTER, 5)
        self.computer_score = wx.StaticText(panel, label='0')
        self.computer_score.SetFont(wx.Font(28, wx.DEFAULT, wx.NORMAL, wx.BOLD))
        self.computer_score.SetForegroundColour(wx.Colour(*self.config['colors']['computer']))
        computer_sizer.Add(self.computer_score, 0, wx.ALL | wx.CENTER, 5)
        box.Add(computer_sizer, 1, wx.ALL | wx.CENTER, 10)
        
        return box
    
    def create_choice_display(self, panel, sizer, title):
        """Create choice display box"""
        box = wx.StaticBoxSizer(wx.VERTICAL, panel, title)
        text = wx.StaticText(panel, label='❓', style=wx.ALIGN_CENTER)
        text.SetFont(wx.Font(48, wx.DEFAULT, wx.NORMAL, wx.BOLD))
        box.Add(text, 0, wx.ALL | wx.CENTER, 10)
        sizer.Add(box, 1, wx.ALL | wx.EXPAND, 10)
        return text
    
    def create_button(self, panel, choice):
        """Create choice button with callback"""
        btn = wx.Button(panel, label=f'{self.config["emojis"][choice]}\n{choice}', size=(150, 100))
        btn.SetFont(wx.Font(14, wx.DEFAULT, wx.NORMAL, wx.BOLD))
        btn.Bind(wx.EVT_BUTTON, lambda e: self.play_round(choice))
        return btn
    
    def set_buttons_enabled(self, enabled):
        """Enable/disable game buttons"""
        for btn in self.buttons:
            btn.Enable(enabled)
    
    def select_rounds(self):
        """Show round selection dialog"""
        dialog = RoundSelectionDialog(self)
        result = dialog.ShowModal()
        dialog.Destroy()
        if result in [3, 5]:
            self.start_game(result)
        else:
            self.Close()
    
    def start_game(self, rounds):
        """Initialize new game"""
        self.state.update({
            'scores': {'player': 0, 'computer': 0},
            'rounds': {'total': rounds, 'current': 0},
            'history': {**self.state['history'], 'rounds': []},
            'active': True
        })
        
        # Update UI
        self.round_label.SetLabel(f'Round: 0/{rounds}')
        self.result_text.SetLabel(f'Best of {rounds}! Make your choice!')
        self.result_text.SetForegroundColour(wx.BLACK)
        self.player_choice.SetLabel('❓')
        self.computer_choice.SetLabel('❓')
        
        self.update_scores()
        self.history_text.SetValue('')
        self.set_buttons_enabled(True)
    
    def play_round(self, player_choice):
        """Play single round using functional approach"""
        if not self.state['active']:
            wx.MessageBox('Start new game!', 'Info', wx.OK | wx.ICON_INFORMATION)
            return
        
        # Game logic
        computer_choice = random.choice(self.config['choices'])
        winner = self.determine_winner(player_choice, computer_choice)
        
        self.state['rounds']['current'] += 1
        if winner != 'draw':
            self.state['scores'][winner] += 1
        
        # Update UI
        self.player_choice.SetLabel(self.config['emojis'][player_choice])
        self.computer_choice.SetLabel(self.config['emojis'][computer_choice])
        
        # Result messages using dictionary
        messages = {
            'player': f'Round {self.state["rounds"]["current"]}: You Win! 🎉',
            'computer': f'Round {self.state["rounds"]["current"]}: Computer Wins! 💻',
            'draw': f'Round {self.state["rounds"]["current"]}: Draw! 🤝'
        }
        
        self.result_text.SetLabel(messages[winner])
        self.result_text.SetForegroundColour(wx.Colour(*self.config['colors'].get(winner, self.config['colors']['draw'])))
        
        # Update state and display
        self.round_label.SetLabel(f'Round: {self.state["rounds"]["current"]}/{self.state["rounds"]["total"]}')
        self.update_scores()
        
        # Record round
        self.state['history']['rounds'].append({
            'round': self.state['rounds']['current'],
            'player': player_choice,
            'computer': computer_choice,
            'winner': winner,
            'message': messages[winner]
        })
        self.update_history()
        
        # Check game end
        if self.state['rounds']['current'] >= self.state['rounds']['total']:
            wx.CallLater(500, self.end_game)
    
    def determine_winner(self, player, computer):
        """Determine round winner"""
        return 'draw' if player == computer else ('player' if self.config['wins'][player] == computer else 'computer')
    
    def update_scores(self):
        """Update score display"""
        self.player_score.SetLabel(str(self.state['scores']['player']))
        self.computer_score.SetLabel(str(self.state['scores']['computer']))
    
    def update_history(self):
        """Update round history using map"""
        lines = list(map(
            lambda r: f"R{r['round']}: {self.config['emojis'][r['player']]} vs {self.config['emojis'][r['computer']]} - {r['message'].split(':')[1].strip()}",
            self.state['history']['rounds']
        ))
        self.history_text.SetValue('\n'.join(lines))
    
    def end_game(self):
        """End game and show results"""
        self.state['active'] = False
        self.set_buttons_enabled(False)
        
        scores = self.state['scores']
        result = 'WIN' if scores['player'] > scores['computer'] else ('LOSS' if scores['computer'] > scores['player'] else 'DRAW')
        
        # Save match
        self.state['history']['matches'].append({
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'rounds': self.state['rounds']['total'],
            'scores': scores.copy(),
            'result': result,
            'details': self.state['history']['rounds'].copy()
        })
        
        # Result messages
        icons = {'WIN': '🏆', 'LOSS': '💻', 'DRAW': '🤝'}
        msg = f'{icons[result]} {"YOU WIN" if result == "WIN" else "COMPUTER WINS" if result == "LOSS" else "TIED"} THE MATCH! {icons[result]}\nFinal: {scores["player"]}-{scores["computer"]}'
        
        dlg = wx.MessageDialog(self, msg, 'Match Complete!', wx.OK | wx.ICON_INFORMATION)
        dlg.ShowModal()
        dlg.Destroy()
    
    def on_new_game(self, event):
        """Start new game"""
        self.select_rounds()
    
    def on_view_history(self, event):
        """View match history using reduce"""
        if not self.state['history']['matches']:
            wx.MessageBox('No matches yet!', 'History', wx.OK | wx.ICON_INFORMATION)
            return
        
        matches = self.state['history']['matches']
        stats = {
            'total': len(matches),
            'wins': functools.reduce(lambda a, m: a + (1 if m['result'] == 'WIN' else 0), matches, 0),
            'losses': functools.reduce(lambda a, m: a + (1 if m['result'] == 'LOSS' else 0), matches, 0)
        }
        
        msg = f"📊 STATISTICS 📊\n\n"
        msg += f"Matches: {stats['total']} | Wins: {stats['wins']} | Losses: {stats['losses']}\n"
        msg += f"Win Rate: {stats['wins']/stats['total']*100:.1f}%\n\n{'='*40}\n\n"
        
        # Show last 5 matches using list slicing
        for m in matches[-5:][::-1]:
            msg += f"🕒 {m['timestamp']}\nBest of {m['rounds']} - Score: {m['scores']['player']}-{m['scores']['computer']} - {m['result']}\n\n"
        
        dlg = wx.MessageDialog(self, msg, 'Match History', wx.OK | wx.ICON_INFORMATION)
        dlg.ShowModal()
        dlg.Destroy()
    
    def on_save(self, event):
        """Save results to file"""
        if not self.state['history']['matches']:
            wx.MessageBox('No matches to save!', 'Error', wx.OK | wx.ICON_WARNING)
            return
        
        try:
            with open('game_results.txt', 'w', encoding='utf-8') as f:
                matches = self.state['history']['matches']
                stats = {'wins': sum(1 for m in matches if m['result'] == 'WIN'),
                        'losses': sum(1 for m in matches if m['result'] == 'LOSS')}
                
                f.write("="*50 + "\nROCK PAPER SCISSORS - RESULTS\n" + "="*50 + "\n\n")
                f.write(f"Matches: {len(matches)} | Wins: {stats['wins']} | Losses: {stats['losses']}\n")
                f.write(f"Win Rate: {stats['wins']/len(matches)*100:.1f}%\n\n{'='*50}\n\n")
                
                for i, m in enumerate(matches, 1):
                    f.write(f"Match #{i} | {m['timestamp']}\n")
                    f.write(f"Best of {m['rounds']} | Score: {m['scores']['player']}-{m['scores']['computer']} | {m['result']}\n")
                    f.write("Rounds:\n")
                    for r in m['details']:
                        f.write(f"  R{r['round']}: {r['player']} vs {r['computer']} - {r['winner'].title()}\n")
                    f.write("\n" + "-"*50 + "\n\n")
            
            wx.MessageBox('Saved to game_results.txt!', 'Success', wx.OK | wx.ICON_INFORMATION)
        except Exception as e:
            wx.MessageBox(f'Error: {str(e)}', 'Error', wx.OK | wx.ICON_ERROR)


def main():
    app = wx.App()
    RockPaperScissorsGame()
    app.MainLoop()

if __name__ == '__main__':
    main()