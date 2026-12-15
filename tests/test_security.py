from app.core.security import hash_password, verify_password

hashed = hash_password("Aarav@123")

print("Hashed:", hashed)
print("Correct password:", verify_password("Aarav@123", hashed))
print("Wrong password:", verify_password("Wrong@123", hashed))


print("Is hash string?", isinstance(hashed, str))
hashed2 = hash_password("Aarav@123")

print("Are hashes same?", hashed == hashed2)