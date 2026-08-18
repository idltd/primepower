from primepower import encode, render, render_flat

VALUES = [1, 2, 3, 4, 5, 6, 8, 9, 12, 16, 18, 30, 36, 64, 72, 81, 144, 216, 256, 360]

print("integer  flat       fully recursive")
for value in VALUES:
    structure = encode(value)
    print(f"{value:7}  {render_flat(structure):10} {render(structure)}")
