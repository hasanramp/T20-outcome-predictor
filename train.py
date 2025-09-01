import numpy as np
import pandas as pd
import csv

countries = {
'SouthAfrica': 0,
'England': 1,
'NewZealand': 2,
'Australia': 3,
'India': 4,
'Pakistan': 5,
'Bangladesh': 6,
'SriLanka': 7,
'WestIndies': 8
}


def get_info(file_no):
    filename = f"t20s_male_csv2/{file_no}_info.csv"
    data = []
    people = []
    info = {}
    teams = []
    with open(filename, "r") as f:
        reader = csv.reader(f)
        for lines in reader:
            try:
                # data.append(lines[2])
                # people.append(lines[3])
                if lines[1] == "date":
                    info['date'] = lines[2]
                    info['year'] = int(lines[2].split("/")[0])
                elif lines[1] == "team":
                    teams.append(lines[2])
                elif lines[1] == "winner":
                    info['winner'] = lines[2]
                    info['loser'] = teams[0] if teams[0] != lines[2] else teams[1]
                elif lines[1] == "player" or lines[1] == "players":
                    info[lines[2]] = info.get(lines[2], []) + [lines[3]]
            except IndexError:
                pass
    
    info['file_no'] = file_no
    return info


def get_filenames():
    file_no_with_years = {}
    with open("t20s_male_csv2/README.txt", "r") as f:
        lines = f.readlines()
        i = 0
        for line in lines:
            line.strip()
            parts = line.split("-")
            year = parts[0]
            file_no = parts[6]
            countries_ = parts[7]

            country1, country2 = countries_.split("vs")
            country1.strip()
            country2.strip()

            country1 = country1.replace(" ", "")
            country2 = country2.replace(" ", "")
            country1 = country1.replace("\n", "")
            country2 = country2.replace("\n", "")

            # print(f"|{country1}|")
            
            if country1 in countries and country2 in countries:
                if year in file_no_with_years:
                    file_no_with_years[year].append([file_no, country1, country2])
                else:
                    file_no_with_years[year] = [[file_no, country1, country2]]
            
            i += 1
    return file_no_with_years

def get_data(file_no_with_years):
    years = {}
    for year, matches in file_no_with_years.items():
        players = {}
        for match in matches:
            fileno, team1, team2 = match
            filename = fileno + '.csv'
            filename = filename.replace(' ', '')
            players_for_particular_match = set()
            with open("t20s_male_csv2/" + filename, 'r') as f:
                file = csv.DictReader(f)
                for lines in file:
                    batsman = lines['striker']
                    batsman.replace(" ", "")
                    bowler = lines['bowler']
                    bowler.replace(" ", "")
                    batting_team = lines['batting_team']
                    batting_team = batting_team.replace(" ", "")
                    bowling_team = lines['bowling_team']
                    bowling_team = bowling_team.replace(" ", "")
                    runs = lines['runs_off_bat']
                    runs = int(runs)
                    wicket_type = lines['wicket_type']
                    players_for_particular_match.add(batsman)
                    players_for_particular_match.add(bowler)

                    if batsman in players:
                        players[batsman][2] += runs
                        players[batsman][14 + countries[bowling_team]] += runs
                        players[batsman][31] += runs
                        players[batsman][32] += 1
                        players[batsman][33] += 1
                        players[batsman][35].add(fileno)
                    else:
                        player = [0] * 38
                        player[0] = batsman
                        player[1] = batting_team
                        player[2] = runs
                        player[5] = 1000
                        player[13 + countries[bowling_team]] = runs
                        player[31] = runs
                        player[32] = 1
                        player[35] = set([fileno])
                        players[batsman] = player
                    
                    if bowler in players:
                        players[bowler][34] += runs
                        players[batsman][35].add(fileno)
                        player[36] += 1
                    else:
                        player = [0] * 38
                        player[0] = bowler
                        player[1] = bowling_team
                        player[5] = 1000
                        player[34] = runs
                        player[35] = set([fileno])
                        player[36] = 1
                        players[bowler] = player
                    
                    if wicket_type != '':
                        players[bowler][3] += 1
                        players[bowler][22 + countries[bowling_team]] += 1
                        players[bowler][33] += 1
                        runs_in_curr_match = players[batsman][31]
                        players[batsman][4] = max(players[batsman][4], runs_in_curr_match)
                        players[batsman][5] = min(players[batsman][5], runs_in_curr_match)
                        # print(runs_in_curr_match, players[batsman][5])
                        strike_rate = runs_in_curr_match * 100 / players[batsman][32]
                        players[batsman][8] = max(players[batsman][8], strike_rate)
                        players[batsman][9] += strike_rate

            players_for_particular_match = list(players_for_particular_match)
            for particular_player in players_for_particular_match:
                players[particular_player][37] += len(players[particular_player][35])
                if players[particular_player][36] > 0:
                    economy = players[particular_player][34] * 6 / players[particular_player][36]
                else:
                    economy = 0
                players[particular_player][12] += economy
                players[particular_player][10] = max(players[particular_player][10], economy)

                if players[particular_player][11] == 0:
                    players[particular_player][11] = economy
                else:
                    players[particular_player][11] = min(economy, players[particular_player][11])

                players[particular_player][4] = max(players[particular_player][4], players[particular_player][31])
                players[particular_player][5] = min(players[particular_player][5], players[particular_player][31])
                players[particular_player][7] = max(players[particular_player][7], players[particular_player][33])
                
                if players[particular_player][32] > 0:
                    strike_rate = players[particular_player][31] * 100 / players[particular_player][32]
                else:
                    strike_rate = 0
                players[particular_player][8] = max(players[particular_player][8], strike_rate)
                players[particular_player][9] += strike_rate
                players[particular_player][31] = 0
                players[particular_player][32] = 0
                players[particular_player][33] = 0
                players[particular_player][34] = 0
                players[particular_player][35] = set()
                players[particular_player][36] = 0

        
        for player in players.keys():
            players[player][9] = players[player][9] / players[player][37]
            players[player][6] = players[player][6] / players[player][37]
        years[year] = players 

    return years

file_no_with_years = get_filenames()
player_data = get_data(file_no_with_years)
info = {}
for matches in file_no_with_years.values():
    for match in matches:
        fileno = match[0].replace(' ', '')
        info[fileno] = get_info(fileno)

X = []
Y = []

for match_info in info.values():
    year = match_info['year']
    players_ = {}
    if year > 2005:
        try:
            winner_team = match_info['winner']
        except KeyError:
            continue
        
        try:
            winner_players = match_info[winner_team]
        except KeyError:
            print("match info: ", match_info)
        loser_team = match_info['loser']
        loser_players = match_info[loser_team]

        j = 5
        while j > 0 and year > 2005:
            data = player_data[str(year)]
            for player in winner_players:
                if player in data:
                    x = data[player]
                    if player in players_:
                        for i in range(2, 38):
                            if i == 35:
                                players_[player][i] = 0
                            elif i == 4:
                                # print(players[player][i])
                                players_[player][i] = max(players_[player][i], x[i])
                            elif i == 5:
                                players_[player][i] = min(players_[player][i], x[i])
                            elif i == 6:
                                players_[player][i] += x[i] / x[37]
                            elif i == 7:
                                # print(players[player][i])
                                players_[player][i] = max(players_[player][i], x[i])
                            elif i == 8:
                                players_[player][i] = max(players_[player][i], x[i])
                            elif i == 9:
                                players_[player][i] += x[i] / x[37]
                            elif i == 10:
                                players_[player][i] = max(players_[player][i], x[i])
                            elif i == 11:
                                players_[player][i] = min(players_[player][i], x[i])
                            elif i == 12:
                                players_[player][i] += x[i] / x[37]
                            else:
                                players_[player][i] += x[i]
                        # print(players[player][2], x[2])
                    else:
                        x[6] = x[6] / x[37]
                        x[9] = x[9] / x[37]
                        x[12] = x[12] / x[37]
                        players_[player] = x

            for player in loser_players:
                if player in data:
                    x = data[player]
                    if player in players_:
                        for i in range(2, 38):
                            if i == 35:
                                players_[player][i] = 0
                            elif i == 4:
                                # print(players[player][i])
                                players_[player][i] = max(players_[player][i], x[i])
                            elif i == 5:
                                players_[player][i] = min(players_[player][i], x[i])
                            elif i == 6:
                                # if x[37] <= 10:
                                #     print(players[player][i])
                                players_[player][i] += x[i] / x[37]
                            elif i == 7:
                                # print(players[player][i])
                                players_[player][i] = max(players_[player][i], x[i])
                            elif i == 8:
                                players_[player][i] = max(players_[player][i], x[i])
                            elif i == 9:
                                players_[player][i] += x[i] / x[37]
                            elif i == 10:
                                players_[player][i] = max(players_[player][i], x[i])
                            elif i == 11:
                                players_[player][i] = min(players_[player][i], x[i])
                            elif i == 12:
                                players_[player][i] += x[i] / x[37]
                            else:
                                players_[player][i] += x[i]
                        # print(players[player][2], x[2])
                    else:
                        x[6] = x[6] / x[37]
                        x[9] = x[9] / x[37]
                        x[12] = x[12] / x[37]
                        players_[player] = x
            
            j -= 1
            year -= 1

        for player, values in players_.items():
            if values[1].strip() == winner_team.replace(" ", ""):
                Y.append(1)
            else:
                Y.append(0)
            X.append(values)

X = pd.DataFrame(X)
Y = np.array(Y, dtype=int)


from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression


numeric_X = X.select_dtypes(include="number").columns
print(numeric_X)
numeric_X = X[numeric_X]

minmaxscaler = MinMaxScaler()

X_train, X_test, y_train, y_test = train_test_split(numeric_X, Y, test_size=0.3, random_state=42)
X_train_scaled = minmaxscaler.fit_transform(X_train)
X_test_scaled = minmaxscaler.transform(X_test)

logistic = LogisticRegression()
logistic.fit(X_train_scaled, y_train)


correct = 0
inconclusive = 0
all_else = 0
print("n matches: ", len(info.values()))
for match_info in info.values():
    year = match_info['year']
    players_ = {}
    if year > 2005:
        try:
            winner_team = match_info['winner']
        except KeyError:
            continue
        
        try:
            winner_players = match_info[winner_team]
        except KeyError:
            print("match info: ", match_info)
        loser_team = match_info['loser']
        loser_players = match_info[loser_team]

        j = 5
        while j > 0 and year > 2005:
            data = player_data[str(year)]
            for player in winner_players:
                if player in data:
                    x = data[player]
                    if player in players_:
                        for i in range(2, 38):
                            if i == 35:
                                players_[player][i] = 0
                            elif i == 4:
                                # print(players[player][i])
                                players_[player][i] = max(players_[player][i], x[i])
                            elif i == 5:
                                players_[player][i] = min(players_[player][i], x[i])
                            elif i == 6:
                                players_[player][i] += x[i] / x[37]
                            elif i == 7:
                                # print(players[player][i])
                                players_[player][i] = max(players_[player][i], x[i])
                            elif i == 8:
                                players_[player][i] = max(players_[player][i], x[i])
                            elif i == 9:
                                players_[player][i] += x[i] / x[37]
                            elif i == 10:
                                players_[player][i] = max(players_[player][i], x[i])
                            elif i == 11:
                                players_[player][i] = min(players_[player][i], x[i])
                            elif i == 12:
                                players_[player][i] += x[i] / x[37]
                            else:
                                players_[player][i] += x[i]
                        # print(players[player][2], x[2])
                    else:
                        x[6] = x[6] / x[37]
                        x[9] = x[9] / x[37]
                        x[12] = x[12] / x[37]
                        players_[player] = x

            for player in loser_players:
                if player in data:
                    x = data[player]
                    if player in players_:
                        for i in range(2, 38):
                            if i == 35:
                                players_[player][i] = 0
                            elif i == 4:
                                # print(players[player][i])
                                players_[player][i] = max(players_[player][i], x[i])
                            elif i == 5:
                                players_[player][i] = min(players_[player][i], x[i])
                            elif i == 6:
                                # if x[37] <= 10:
                                #     print(players[player][i])
                                players_[player][i] += x[i] / x[37]
                            elif i == 7:
                                # print(players[player][i])
                                players_[player][i] = max(players_[player][i], x[i])
                            elif i == 8:
                                players_[player][i] = max(players_[player][i], x[i])
                            elif i == 9:
                                players_[player][i] += x[i] / x[37]
                            elif i == 10:
                                players_[player][i] = max(players_[player][i], x[i])
                            elif i == 11:
                                players_[player][i] = min(players_[player][i], x[i])
                            elif i == 12:
                                players_[player][i] += x[i] / x[37]
                            else:
                                players_[player][i] += x[i]
                        # print(players[player][2], x[2])
                    else:
                        x[6] = x[6] / x[37]
                        x[9] = x[9] / x[37]
                        x[12] = x[12] / x[37]
                        players_[player] = x
            
            j -= 1
            year -= 1
    
    winner_prob = 0
    n_win_players = 0
    n_lose_players = 0
    loser_prob = 0
    for winner_player in winner_players:
        if winner_player in players_: 
            x = players_[winner_player][2:]
            x.pop(33)
            x = np.array(x, dtype=float)
            winner_prob += logistic.predict([x])
            n_win_players += 1
    for loser_player in loser_players:
        if loser_player in players_:
            x = players_[winner_player][2:]
            x.pop(33)
            x = np.array(x, dtype=float)
            # loser_prob += logistic.predict(x.reshape(-1, 1))
            loser_prob += logistic.predict([x])
            n_lose_players += 1

    # if n_win_players == 0 or n_lose_players == 0:
    #     inconclusive += 1
    # # elif (winner_prob / n_win_players) >= (loser_prob / n_lose_players):
    # #     correct += 1
    if winner_prob >= loser_prob:
        correct += 1
    else:
        all_else += 1

print(correct)
print(inconclusive)
print(all_else)

# correct: 56.86
# incorrect: 42.76
# inconclusive: 3.708+e-3