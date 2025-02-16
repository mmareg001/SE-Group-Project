import random

codelisttray = [] #To hold the new codes generated
codelist = [123456789]  #Temporary placeholder for full list of code stored
retries = 0

parta = []
partb = []

#Will generate code of school strcutre
def schoolcodegen(amount):
    global codelisttray
    
    parta = genparta()
    
    #Check first 5 for uniqness
    while any(str(code)[:5] == parta for code in codelisttray + codelist):
        parta = genparta()
        retries += 1
        if retries > 10:
            print("Error: Could not generate a unique code.")
            return
            
    while amount >= 1:
        print(parta)
        code = 0        
        partb = genpartb()
        
        code = ''.join(parta + partb)
        codelisttray.append(code)
        amount -= 1
    
    return codelisttray   
        
#Will generate unique random code
def communitycodegen(amount):
    global codelisttray
    while amount >= 1:
        code = 0
        parta = genparta()
        
        while any(str(code)[:5] == parta for code in codelisttray + codelist):
            parta = genparta()
            retries += 1
            if retries > 10:
                print("Error: Could not generate a unique code.")
                return
                    
        partb = genpartb()
            
        code = ''.join(parta + partb)
        codelisttray.append(code)
        amount -= 1
        
    return(code) 
        
def genparta(): #Generate first 5
    return ''.join([str(random.randrange(0, 9)) for _ in range(5)])
            
def genpartb(): #Generate last 4
    return ''.join([str(random.randrange(0, 9)) for _ in range(4)])

def emptytray():
    global codelisttray
    codelisttray = []