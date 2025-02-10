class Key:
    '''
    this class contains various variables related to encrypting and decrypting numbers
    Takes 2 large prime numbers, they have to be prime or the key won't work
    
    generates keys for RSA encryption based on the 2 prime numbers
    make sure the primes you are using are larger than the message you are going to encrypt
    '''
    def __init__(self, prime1, prime2):
        r = (prime1 - 1) * (prime2 - 1)
        self.pubKey = [17 , prime1 * prime2]
        self.privKey = GeneratePrivKey(self.pubKey[0], r)
        
        # debug code, needed to check variables
        #print("pubkey: ", self.pubKey)
        #print("r: ", r)
        #print("privkey: ", self.privKey)


def GeneratePrivKey(a, b):
    '''
    finds and returns the private key using the extended euclidean algorithm
    '''
    results = []
    while a != 0:
        results.append([a, b])
        a, b = b%a, a
    
    a = 0
    b = 1
    while len(results) != 0:
         a, b = b - (results[-1][1]//results[-1][0]) * a, a
         results.pop()

    return a
         

def Encrypt(pubKey, message):
    '''
    encrypts message using a public key, message must be an integer
    Returns encrypted message
    '''
    return pow(message, pubKey[0], pubKey[1]) # we use python's built in pow() function as it has an optional modulus parameter which curcumvents overflows

def Decrypt(privKey, pubKey, ciphertext):
    '''
    decrypts message using a private key, keys and cyphertext must be related
    Returns decrypted message
    '''
    return pow(ciphertext, privKey, pubKey[1])

#Debug code, testing if a message can be encoded properly
'''
keys = Key(829, 853)
message = 7
print(message)
message = Encrypt(keys.pubKey, message)
print(message)
message = Decrypt(keys.privKey, keys.pubKey, message)
print(message)
'''

'''
TODO:
    - System to encode strings into integers for encryption (use python's built in function ord())
    - System to convert encoded strings back
'''

