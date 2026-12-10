# DORA DeDup

## Command examples

```powershell
python run.py --status # for checking cache
```
```powershell
python run.py --fuzzy --delay 5 --max-hours 10
```

```powershell
python run.py --repeat --fuzzy --delay 5 --max-hours 10
```

```powershell
python run.py --install-task --fuzzy --delay 5 --max-hours 10
```

```powershell
python run.py --remove-task
```

```powershell
python run.py --year 2026
python run.py --year-range 2020-2026
```

## TOML examples

```toml
[institute]
names = ["eawag", "empa", "wsl", "psi"]
year_range = "2026"

[[schedule.windows]]
days = ["sat", "sun"]
start = "08:00"
end = "18:00"

[[schedule.windows]]
days = ["mon"]
start = "20:00"
end = "06:00"
```