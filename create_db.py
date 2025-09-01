'''
  * match_id
  * season
  * start_date
  * venue
  * innings
  * ball
  * batting_team
  * bowling_team
  * striker
  * non_striker
  * bowler
  * runs_off_bat
  * extras
  * wides
  * noballs
  * byes
  * legbyes
  * penalty
  * wicket_type
  * player_dismissed
  * other_wicket_type
  * other_player_dismissed
'''

import csv

# Getting year wise matches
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

years = {}
#  1            2       3           4               5                   6                       7                       8               9               
# Player name, team, Total runs, total wickets, highest run score, lowest run score, total wickets taken, highest wickets taken, runs against..., wickets against...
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
                    player[36] += 1
                    players[bowler] = player
                
                if wicket_type != '':
                    players[bowler][3] += 1
                    players[bowler][22 + countries[bowling_team]] += 1
                    players[bowler][33] += 1
                    players[batsman][4] = max(players[batsman][4], players[batsman][31])
                    players[batsman][5] = min(players[batsman][5], players[batsman][31])
                    strike_rate = players[batsman][31] * 100 / players[batsman][32]
                    players[batsman][8] = max(players[batsman][8], strike_rate)
                    players[batsman][9] += strike_rate

        players_for_particular_match = list(players_for_particular_match)
        for particular_player in players_for_particular_match:
            players[particular_player][31] = 0
            players[particular_player][32] = 0
            players[particular_player][33] = 0
            players[particular_player][37] += len(players[particular_player][35])
            players[particular_player][35] = set()
            players[particular_player][36] = 0
            players[particular_player][4] = max(players[particular_player][4], players[particular_player][31])
            players[particular_player][5] = min(players[particular_player][5], players[particular_player][31])
            
            if players[particular_player][32] > 0:
                strike_rate = players[particular_player][31] * 100 / players[particular_player][32]
            else:
                strike_rate = 0
            players[particular_player][8] = max(players[particular_player][8], strike_rate)
            players[particular_player][9] += strike_rate

    
    for player in players.keys():
        print(players[player][9], players[player][37])
        players[player][9] = players[player][9] / players[player][37]
    years[year] = players 

import pandas as pd

for year, players in years.items():
    data = players.values()
    data = list(data)
    columns = ["Player Name", "Team", "Total no. of runs in year", "total wickets", "highest run score", "lowest run score", "avg wickets taken", "highest wickets taken", "highest strike rate", "avg strike rate", "highest economy", "lowest economy", "avg economy", "runs against aus", "runs against eng", "runs against nz", "runs against sa", "runs against ind", "runs against ban", "runs against pak", "runs against sl", "runs against wi", "wickets against aus", "wickets against eng", "wickets against nz", "wickets against sa", "wickets against ind", "wickets against ban", "wickets against pak", "wickets against sl", "wickets against wi", "a", "b", "c", "d", "e", "f", "g"]
    # print(len(columns))
    df = pd.DataFrame(data, columns=columns)
    df = df.iloc[:, :31]
    df.to_csv(f"data/{year}.csv", index=False)