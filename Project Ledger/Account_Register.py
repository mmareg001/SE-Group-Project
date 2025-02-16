from UniqueCodedGenerator import *

task = True
communityacclist = []
schoolacclist = []
 
while task == True:
    acc_type = input("Account type: ")
    
    match acc_type:
        case "1": # Create student accouunt ID code (for school educators)
            try:
                create = int(input("Enter amount desired: "))
                gencodes = schoolcodegen(create)
            except ValueError:
                print("Please enter a number")
                continue
            
            print(gencodes)
            
            confirm = input("Confirm generation (Y/N): ") # For user to double check generated data before commiting to database
            if confirm.lower() == "y":
                codelist += gencodes
                emptytray()
                print(gencodes, "\n", codelist)
                
            elif confirm.lower() == "n":
                emptytray()
                print(gencodes, "\n", codelist)
                
            else:
                print("Unrecognized input. Generation Terminated")
                emptytray()
            
        case "2": # Create community account
            FUsername = str(input("Enter First Name: "))
            LUsername = str(input("Enter Last Name: "))
            code = communitycodegen(1)
            
            print("Code: ", code, 
                  "\nFirst Name: ", FUsername, 
                  "\nLast Name: ", LUsername)

            confirm = input("Confirm information (Y/N): ") # For user to double check generated data before commiting to database
            if confirm.lower() == "y" or "yes":
                communityacclist.append([code, FUsername, LUsername])
                emptytray()
                print(communityacclist)
                
            elif confirm.lower() == "n" or "no":
                emptytray()
                break
            
            else:
                print("Unrecognized input. Generation Terminated")
                emptytray()
            
        case "3": # Create student account based on generated code 
            code = input("Enter your given code: ")
            FUsername = str(input("Enter First Name: "))
            LUsername = str(input("Enter Last Name: "))
            
            if (str(stored_code) == str(code) for stored_code in codelist) and len(code) == 9:
                schoolacclist.append([code, FUsername, LUsername])
                print("Sucessfully created account.")
                print(schoolacclist)
            else:
                print("Error user code not found.")
                
        case "4": #Create educator account
            FUsername = str(input("Enter First Name: "))
            LUsername = str(input("Enter Last Name: "))
            Schname = str(input("Enter School Name: "))
            print(FUsername, LUsername, Schname)
            
            confirm = input("Confirm information (Y/N): ") # For user to double check generated data before commiting to database
            if confirm.lower() == "y" or "yes":
                schoolacclist.append(["Educator", FUsername, LUsername, Schname])
                print(schoolacclist)
                
            elif confirm.lower() == "n" or "no":
                break
            
            else:
                print("Unrecognized input. Generation Terminated")
                emptytray()