with open('frontend/src/App.tsx', 'r') as f:
    text = f.read()

lines = text.split('\n')
start_idx = -1
for i, line in enumerate(lines):
    if '<div className="bg-white rounded-[2rem] shadow-sm border border-slate-200 p-8 sm:p-12">' in line:
        start_idx = i
        break

if start_idx != -1:
    print(f"Found START at {start_idx}")
    for i in range(start_idx, min(start_idx+15, len(lines))):
        print(f"{i}: {lines[i]}")
else:
    print("NOT FOUND")
