Made by user:
initial_run -- I spotted that agent sometimes gets puzzle description and constrains wrong. I added some clarifyng steps to system pormt and it started to solve 4 puzzles instaed of 2. Here are the lines:
        '        Step 1: Extract all explicit constraints from the problem.\n'
        '        Step 2: List any assumptions you are adding that are NOT stated.\n'
        '        Step 3: Verify whether those assumptions are justified.\n'
