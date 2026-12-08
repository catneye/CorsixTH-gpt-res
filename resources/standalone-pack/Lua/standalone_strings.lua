-- Standalone replacement for the legacy Lang-0.dat string table.
--
-- This first version intentionally supplies readable placeholders for legacy
-- string IDs. Replace these values with the authored English/Russian strings
-- as the standalone game content is designed. The table shape mirrors the
-- numeric sections consumed by Lua/languages/original_strings.lua.

local S = {}
for section = 1, 64 do
  S[section] = {}
  for index = 1, 256 do
    S[section][index] = ("Text %02d-%03d"):format(section, index)
  end
end

S[1] = {
  "Nurse", "Doctor", "Handyman", "Receptionist", "Surgeon", "Staff",
}

S[2] = {
  "Unused", "Desk", "Cabinet", "Door", "Bench", "Table", "Chair",
  "Drinks machine", "Bed", "Inflator", "Pool table", "Reception desk",
  "Table", "Cardio machine", "Scanner", "Console", "Screen", "Litter bomb",
  "Couch", "Sofa", "Crash trolley", "Television", "Ultrascanner",
  "DNA fixer", "Cast remover", "Hair restorer", "Slicer", "X-ray machine",
  "Radiation shield", "X-ray viewer", "Operating table", "Lamp",
  "Toilet sink", "Operating sink", "Operating sink", "Surgeon screen",
  "Lecture chair", "Projector", "Bed", "Pharmacy cabinet", "Computer",
  "Atom analyser", "Blood machine", "Fire extinguisher", "Radiator", "Plant",
  "Electrolyser", "Jelly moulder", "Gates of Hell", "Bed", "Bin", "Toilet",
  "Swing door", "Swing door", "Shower", "Auto-autopsy", "Bookcase",
  "Video game", "Entrance left", "Entrance right", "Skeleton",
  "Comfortable chair",
}

S[5] = {
  "North Clinic", "West Hospital", "Green Valley", "Riverside",
  "Central Medical", "Pinewood", "Lakeside", "Hilltop",
  "Meadowbrook", "Oakfield", "Sunnydale", "Brookside",
  "Redwood", "Fairview", "Newbridge", "Kingswell",
  "Eastborough", "Southgate", "Woodlands", "Highfield",
  "Clearwater", "Stonebridge", "Parkside", "Grandview",
}

S[6] = {
  "January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December",
}

S[7] = {
  "Unused", "Unused", "Unused", "Money in", "Money out", "Wages",
  "Balance", "Visitors", "Cures", "Deaths", "Reputation",
  "One month", "Three months", "One year",
}

S[8] = {
  "Unused", "Wages", "Hire staff", "Buy object", "Build room", "Cure",
  "Buy land", "Treatment", "Final treatment", "Cure", "Deposit",
  "Advance", "Research", "Drinks", "Jukebox", "Cheat", "Heating",
  "Insurance", "Bank loan", "Loan repayment", "Loan interest",
  "Research bonus", "Drug cost", "Overdraft", "Severance",
  "General bonus", "Sell object", "Personal bonus", "Emergency bonus",
  "Vaccination", "Epidemic fine", "Compensation", "VIP award",
  "Epidemic fine", "End of year bonus", "Trophy bonus",
  "Machine replacement",
}

local first_names = {
  "Alex", "Sam", "Jamie", "Morgan", "Taylor", "Jordan", "Casey",
  "Robin", "Riley", "Avery", "Drew", "Cameron", "Lee", "Chris",
  "Pat", "Kim", "Dana", "Jesse", "Kerry", "Leslie", "Shawn",
  "Terry", "Hayden", "Sky", "Quinn", "Reese", "Ari", "Blake",
  "Devon", "Emery", "Finley", "Harper", "Rowan",
}
S[9] = first_names

S[10] = {
  "Smith", "Jones", "Brown", "Taylor", "Wilson", "Davies", "Evans",
  "Thomas", "Roberts", "Johnson", "Walker", "Wright", "Thompson",
  "White", "Green", "Hall", "Wood", "Harris", "Martin", "Clarke",
  "Lewis", "Jackson", "Hill", "Scott", "Young", "King",
}

S[34] = {
  "Receptionist", "General", "Nurse", "Junior", "Doctor", "Surgeon",
  "Psychiatrist", "Consultant", "Researcher",
}

S[42] = {
  "Health Minister", "Mayor", "Hospital Inspector", "Regional Director",
  "Medical Commissioner", "Research Director", "Public Health Officer",
  "City Councillor", "Finance Minister", "Chief Inspector", "VIP Guest",
}

S[43] = {
  "Standalone Hospital Project", "Created with CorsixTH",
  "Original string table replaced by standalone content",
}

S[46] = {}
for i = 1, 37 do
  S[46][i] = ("Staff description %02d"):format(i)
end
S[46][38] = "."

S[47] = {}
S[48] = {}
for i = 1, 15 do
  S[47][i] = ("Positive staff description %02d"):format(i)
  S[48][i] = ("Negative staff description %02d"):format(i)
end
S[47][16] = "."
S[48][16] = "."

S[49] = {
  "In queue", "Expected", "Entered", "Maximum queue size",
}

-- The legacy letter parser expects "." section separators and a final "..".
S[39] = {
  "Welcome to your new hospital.//Your team is ready to begin.",
  ".",
  "Build useful rooms and provide good patient care.",
  ".",
  "Keep your staff rested and your equipment in working order.",
  ".",
  "Watch your finances and expand when the hospital is ready.",
  ".",
  "Research new treatments and improve your hospital.",
  ".",
  "A successful hospital is built one decision at a time.",
  ".",
  "Thank you for playing this standalone hospital project.",
  ".",
  "Good luck.",
  ".",
  "Your hospital is progressing well.",
  ".",
  "Remember to maintain your machines.",
  ".",
  "Keep patients comfortable and staff trained.",
  ".",
  "Expand your services carefully.",
  ".",
  "..",
}

-- Twelve placeholder level introductions.
S[54] = { [1] = "" }
local intro_index = 2
S[54][intro_index] = "."
intro_index = intro_index + 1
for level = 1, 12 do
  S[54][intro_index] = ("Welcome to hospital level %02d. Build, diagnose and treat."):format(level)
  intro_index = intro_index + 1
  S[54][intro_index] = "."
  intro_index = intro_index + 1
end
S[54][intro_index] = ".."

-- The room description parser expects 25 sections starting at index 14.
-- Replace the generic 256-entry placeholder section with the exact structure.
S[57] = {}
for i = 1, 13 do
  S[57][i] = ("Room text placeholder %02d"):format(i)
end
local room_index = 14
S[57][room_index] = "."
room_index = room_index + 1
for room = 1, 25 do
  S[57][room_index] = "A room in the hospital. Place suitable equipment and staff here."
  room_index = room_index + 1
  S[57][room_index] = "."
  room_index = room_index + 1
end
S[57][room_index] = ".."

S[59] = {
  "Unused", "Unused", "Unused", "Unused",
  "Dying", "Awaiting decision", "Queueing for %s", "On the way to %s",
  "Cured", "Fed up", "Sent home", "Sent to another hospital",
  "Diagnosed: %s", "Possible diagnosis: %s", "Diagnosis progress",
  "No diagnosis available", "No treatment available",
  "Waiting for diagnosis rooms", "Waiting for treatment rooms",
  "Prices too high", "VIP", "Health inspector", "Emergency: %s",
  "Waiting for a patient", "Epidemic: sent home", "Contagious",
  "Psychiatrist", "Wandering", "Tiredness", "Ability",
  "Machine strength: %d", "Times used: %d", "Queue size: %d",
  "Expected queue: %d", "Going to repair %s",
}

S[60] = {
  "Hospital progress report", "Very unhappy", "Quite unhappy",
  "More drinks machines needed", "Too hot", "Too cold",
  "Population percentage", "Winning conditions",
}

S[64] = {
  "Reputation", "Balance", "Population", "Number cured",
  "Percentage killed", "Hospital value", "Percentage cured",
}


-- The legacy original_strings.lua menu parser scans section 23 until "..".
-- Supply twelve menu groups instead of leaving the generic placeholders in
-- place; each group is separated by "." and the list ends with "..".
local menu_groups = {
  {"File", "Options", "Display", "Charts", "Debug"},
  {"Load", "Save", "Restart", "Quit"},
  {"Sound", "Announcements", "Music", "Sound volume",
   "Announcement volume", "Music volume", "Autosave", "Game speed", "Jukebox"},
  {"High resolution", "Low resolution", "Shadows"},
  {"Statement", "Casebook", "Policy", "Research", "Graphs",
   "Staff listing", "Bank manager", "Status", "Briefing"},
  {"Object cells", "Entry cells", "Keep-clear cells", "Navigation bits",
   "Remove walls", "Remove objects", "Display pager", "Mapwho checking",
   "Plant pagers", "Porter pagers", "Pixbuf cells", "Navigation debug",
   "Show navigation cells", "Machine pagers", "Room status",
   "Large cells", "Help hotspots", "Win game animation",
   "Win level animation", "Lose game animation 1", "Lose game animation 2",
   "Lose game animation 3", "Lose game animation 4", "Lose game animation 5",
   "Lose game animation 6", "Lose game animation 7"},
  {"Load game 1", "Load game 2", "Load game 3", "Load game 4",
   "Load game 5", "Load game 6", "Load game 7", "Load game 8"},
  {"Save game 1", "Save game 2", "Save game 3", "Save game 4",
   "Save game 5", "Save game 6", "Save game 7", "Save game 8"},
  {"100%", "90%", "80%", "70%", "60%", "50%", "40%", "30%", "20%", "10%"},
  {"Volume 1", "Volume 2", "Volume 3"},
  {"Volume 1", "Volume 2", "Volume 3"},
  {"Slowest", "Slower", "Normal", "Maximum speed", "Fastest"},
}
S[23] = {}
local menu_index = 2
for group_index, group in ipairs(menu_groups) do
  for item_index, item in ipairs(group) do
    S[23][menu_index] = item
    menu_index = menu_index + 1
  end
  if group_index < #menu_groups then
    S[23][menu_index] = "."
    menu_index = menu_index + 1
  end
end
S[23][menu_index] = ".."

return S
