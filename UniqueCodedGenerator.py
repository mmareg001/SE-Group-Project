import random

codelisttray = [] #To hold the new codes generated
codelist = [1234567, 2345678, 3456789]  #Temporary placeholder for full list of code stored

parta = []
partb = []

#Will generate code of school strcutre
def schoolcodegen(amount): 
    parta = genparta()
    
    #Check first 5 for uniqness
    while any(str(code)[:5] == parta for code in codelisttray + codelist):
        parta = genparta()
            
    while amount > 0:
        partb = genpartb()
        
        code = ''.join(parta + partb)
        codelisttray.append(int(code))
        amount -= 1
        
        
#Will generate unique random code
def communitycodegen(i):
    while i > 0:
        
        parta = genparta()
        
        while any(str(code)[:5] == parta for code in codelisttray + codelist):
            parta = genparta()
            
        partb = genpartb()
            
        code = ''.join(parta + partb)
        codelisttray.append(int(code))
        i -= 1 
        
    else:
        print("Error at 17")
        
def genparta(): #Generate first 5
    return ''.join([str(random.randrange(0, 9)) for _ in range(5)])
            
def genpartb(): #Generate last 4
    return ''.join([str(random.randrange(0, 9)) for _ in range(4)])

schoolcodegen(7)     #Example to call upon function with amount inserted
communitycodegen(7)
print(codelisttray)     #Test
