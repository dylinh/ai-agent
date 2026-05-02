from functions.get_file_content import get_file_content

get_file_content("calculator", "lorem.txt")
print(get_file_content("calculator", "main.py"))
print(get_file_content("calculator", "pkg/calculator.py"))
print(get_file_content("calculator", "/bin/cat.py"))
print(get_file_content("calculator", "/pkg/does_not_Exist.py"))

