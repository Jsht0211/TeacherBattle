'''
contributors: Joe
(If you made contribution, please add your name in the description in the 'gametick()' fucntion)

update log:

23-11-2025: 413 lines
Joe made the basic game

24-11-2025: 432 lines
Joe made the bot smarter

'''

import time
import random
import os
import json


#global variables
teachers = {}
settings = {}



#tool functions
def style(text, bold=True, italic=False):
    return ("\033[1m" if bold else "") + ("\033[3m" if italic else "") + str(text) + ("\033[0m" if (bold or italic) else "")

def clr():
    os.system("cls" if os.name == "nt" else "clear")

def line(ratio=1):
    if ratio == 0: return
    print("-"*int(ratio*50))

def wait(ln=1):
    line(ln)
    print(style("Enter anything to continue..."))
    input()

def error(msg, ln=1):
    line(ln)
    print(style("Error: " +  str(msg), True, True))

def message(msg, ln=1):
    line(ln)
    print(str(msg))

def title(msg, ln=1):
    message(style(msg), ln)

def scan(cls, msg="", start=None, end=None, out_of_range_msg="Data out of range", excluding=set(), excluding_msg="Data not available", skip=False, ln=1): #using set for lowering time complexity
    excluding = set(excluding)
    while True:
        line(ln)
        try:
            data = input(msg)
            if skip and data == "":
                return None
            data = cls(data)
            if start and end:
                if data < start or data > end:
                    if "__input__" in out_of_range_msg:
                        out_of_range_msg = out_of_range_msg.replace("__input__", data)
                    error(out_of_range_msg)
                    continue
            if data in excluding:
                if "__input__" in excluding_msg:
                    excluding_msg = excluding_msg.replace("__input__", data)
                error(excluding_msg)
                continue
            return data
        except:
            error("Invalid data type")

#dict functions
def getByIdx(dic, idx): #get dict item by index
    return list(dic.items())[idx]

def find_if(dic, func): #get dict item by condition
    for i in dic.items():
        if func(i): return i
    return None



#Teacher class
class Teacher:
    #initialization
    def __init__(self, name, max_health: float, skills): #For skills, negative = attacking damage, positive = healing (example at the fucntion 'newTeacher()' below)
        self.name = name
        self.max_health = max_health
        self.health = max_health
        self.skills = skills.copy()
        self.enemy = None
    
    #overridden operators
    #print as str
    def __str__(self):
        sk = ""
        for idx, (i, j) in enumerate(self.skills.items()):
            sk += f"Skill {idx+1}: '{i}' --- {abs(j)} {'heal' if j > 0 else 'damage'}\n"
        return (
            f"\nName: {self.name}\n" +
            f"Max health: {self.max_health}\n" +
            (f"Health: {self.health}\n" if (self.enemy is not None) else "") +
            sk
        )
    def __repr__(self):
        return str(self)

    def __iter__(self):
        yield "name", self.name
        yield "max_health", self.max_health
        yield "skills", self.skills
    @staticmethod
    def fromDict(dic):
        return Teacher(dic["name"], dic["max_health"], dic["skills"])
    


    def validate(self):
        if self.health > self.max_health:
            self.health = self.max_health
        elif self.health < 0:
            self.health = 0

    def addSkill(self, skill, value):
        if skill in self.skills:
            error(f"Skill '{skill}' already exists")
            return False
        else:
            self.skills[skill] = value
            message(f"Skill '{skill}' has been successfully added to {self.name}!")
            return True

    def useSkill(self, skill):
        if skill in self.skills:
            sk = self.skills[skill]
        else:
            error(f"Skill '{skill}' doesn't exist")
            return False
        prefix = f"{self.name} uses '{skill}', "
        if sk > 0:
            self.health += sk
            message(prefix + f"healing {sk} health!")
        else:
            if self.enemy is None: 
                error(f"'{self.name}' doesn't have an enemy")
                return False
            self.enemy.health += sk
            message(prefix + f"causing {-sk} damage to {self.enemy.name}!")
        return True

    def setEnemy(self, enmName):
        if enmName in teachers:
            self.enemy = teachers[enmName]
            return True
        else:
            error(f"Enemy '{enmName}' doesn't exist")
            return False





#tool functions relating to Teacher
def newTeacher(name="Unknown", max_health=100, skills={"Scolding": -15}, teacher=None): #use newTeacher(teacher=Teacher(...)) to create a teacher from existing teachers
    if teacher is not None:
        if teacher.name not in teachers:
            teachers[teacher.name] = teacher
            return teachers[teacher.name]
        else:
            error(f"Teacher '{teacher.name}' already exists")
            return False
    if name not in teachers:
        teachers[name] = Teacher(name, max_health, skills)
        return teachers[name]
    else:
        error(f"Teacher '{name}' already exists")
        return False

def showTeachers(ln=1):
    for i, j in enumerate(teachers.values()):
        line(ln)
        print("No.", i+1)
        print(j)

def scanTeacher(ln=1):
    name = scan(str, "Name: ", excluding=set(teachers), excluding_msg="Teacher '__input__' already exists", ln=ln)
    max_health = scan(float, "Max health: ", 1e-10, 1e10, ln=0.5)
    temp = Teacher(name, max_health, {})
    count = 0
    while True:
        count += 1
        skname = scan(str, f"Skill {count}: ", ln=0.5)
        skstat = scan(float, f"Skill stat.{'(Enter nothing to quit)' if count > 1 else ''}: ", -1e5, 1e5, skip=count > 1, ln=0.25)
        if skstat == None:
            break
        if not temp.addSkill(skname, skstat):
            count -= 1
    return temp





#game functions
mode = -1
path = "TeacherBattle_SavedData.json"
def saveGame():
    res = {"Teachers": {}, "Settings": {}}
    for i, j in teachers.items():
        res["Teachers"][i] = dict(j)
    for i, j in settings.items():
        res["Settings"][i] = j
    with open(path, 'w') as file:
        json.dump(res, file)

def loadGame():
    global teachers, settings
    if os.path.exists(path):
        with open(path, 'r') as file:
            temp = json.load(file)
            for i, j in temp["Teachers"].items():
                teachers[i] = Teacher.fromDict(j)
            for i, j in temp["Settings"].items():
                settings[i] = j
    else:
        teachers = { #default teachers
            "Frankie Ng": Teacher("Frankie Ng", 100, {"頂緊": 20, "撐大家": 16, "同行者": -18}),
            "Ho Man Tin": Teacher("Ho Man Tin", 140, {"Labubu?!": -16, "While loop": 13, "Being late": -21})
        }
        settings = { #default settings
            "placeholder": True
        }

def quickFightPage():
    title("Quick fight")
    if len(teachers) == 0:
        error("There are no teachers that can join the fight")
        wait()
        return
    opp = scan(int, 
'''Choose your opponent:

1. Play in person
2. Play with bot

Your choice(Enter nothing to quit): '''
    , 1, 2, skip=True)
    if opp is None:
        return
    clr()
    t1, t2 = None, None

    title("Teachers: ")
    showTeachers()
    t1 = getByIdx(teachers, scan(int, "Choose your teacher: ", 1, len(teachers)) - 1)[1]
    clr()

    if opp == 1:
        title("Teachers: ")
        showTeachers()
        t2 = getByIdx(teachers, scan(int, "Choose your opponent's teacher: ", 1, len(teachers)) - 1)[1]
    else:
        t2 = random.choice(list(teachers.values()))

    clr()
    message(f"You chose: {t1.name}")
    message(f"Your opponent chose: {t2.name}")
    wait()

    start = time.time()
    t1.setEnemy(t2.name)
    t2.setEnemy(t1.name)
    winner = "Nobody"
    while True:
        clr()
        title(f"{t1.name}'s status(P1): ")
        message(t1)
        sk1 = scan(int, "Choose the skill you want to use: ", 1, len(t1.skills)) - 1
        t1.useSkill(getByIdx(t1.skills, sk1)[0])
        t1.validate()
        t2.validate()
        wait()
        if str(t2.health) == '0':
            winner = "You"
            break
        
        clr()
        title(f"{t2.name}'s status(P2): ")
        message(t2)
        if opp == 1:
            sk2 = scan(int, "Choose the skill you want to use: ", 1, len(t2.skills)) - 1
            t2.useSkill(getByIdx(t2.skills, sk2)[0])
        else: #bot
            sk2 = find_if(t2.skills, lambda x: -x[1] >= t1.health)
            if sk2: #if the skill can kill the plax[1]er in one round, use that skill
                t2.useSkill(sk2[0])
            else:
                sk2 = find_if(t2.skills, lambda x: x[1] > 0)
                if t2.health == t2.max_health:
                    sk2 = find_if(t2.skills, lambda x: x[1] < 0)
                    t2.useSkill(sk2[0])
                elif (t2.health < (t2.max_health / 2) or find_if(t1.skills, lambda x: -x[1] >= t2.health)) and sk2: #if health < 50% or the plax[1]er has a skill that can kill the bot in one round, heal the bot
                    t2.useSkill(sk2[0])
                else: #else, randomly use a skill
                    t2.useSkill(random.choice(list(t2.skills)))
        t1.validate()
        t2.validate()
        wait()
        if str(t1.health) == '0':
            winner = "Your opponent"
            break
    clr()
    title(f"{winner} won!")
    t1.enemy = None
    t2.enemy = None
    t1.health = t1.max_health
    t2.health = t2.max_health
    wait()




def createTeachers():
    title("Create new teacher")
    t = newTeacher(teacher=scanTeacher())
    message(f"Teacher '{t.name}' has been created successfully!")
    wait()

def deleteTeachers():
    global teachers
    while True:
        title("Delete teacher")
        if len(teachers) == 0:
            error("There are no teachers that can be deleted")
            wait()
            return
        showTeachers()
        idx = scan(int, "Choose the teacher to be deleted(Enter nothing to quit): ", 1, len(teachers), skip=True)
        if idx is not None:
            t = getByIdx(teachers, idx - 1)[0]
            message(f"Teacher '{t}' has beem deleted successfully!")
            del teachers[t]
            wait()
            clr()
        else:
            break

def settingsPage():
    global settings
    while True:
        title("Settings")
        message("Choose option: ")
        print()
        for idx, (i, j) in enumerate(settings.items()):
            print(f"{idx+1}. {i}: {'On' if j else 'Off'}")
        opt = scan(int, "\nYour choice(Enter nothing to quit): ", 1, len(settings), skip=True, ln=0)
        if opt is not None:
            opt = getByIdx(settings, opt - 1)[0]
            print(opt)
            clr()

            title(opt)
            settings[opt] = bool(scan(int, 
'''1. Turn it off
2. Turn it on

Your choice: '''
            , 1, 2) - 1)
            message("Modified successfully!")
            wait()
            clr()
        else:
            return
 


        

def gametick():
    if mode == 0:
        saveGame()
        message("Game saved successfully!")
        exit()
    elif mode == 1:
        quickFightPage()
    elif mode == 2:
        title("Teachers: ")
        showTeachers()
        wait()
    elif mode == 3:
        createTeachers()
    elif mode == 4:
        deleteTeachers()
    elif mode == 5:
        title("Description")
        message("This is a game developed by Joe. In the game, you can create different teachers to fight with other people or bots. Teachers can use their skills to heal themselves or attack others. A negative value stands for damage and a positive one stands for healing. You can modify some of the options in the 'Settings' page.")
        wait()
    elif mode == 6:
        settingsPage()






#game starts
clr()
loadGame()
print(style("Welcome to Teacher Battle v1.0!", True, True))
while True:
    title("Main page")
    mode = scan(int, 
'''Choose a mode:

0. Exit
1. Quick fight
2. Check out teachers
3. Create new teacher
4. Delete teacher
5. Description
6. Settings

Your choice: '''
, 0, 6)
    clr()
    gametick()
    clr()
