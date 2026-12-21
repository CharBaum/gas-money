# Gas Money

A small phone-friendly page that works out what friends owe for gas on a ride.

Total = miles ÷ MPG × price per gallon, with an optional round-trip toggle and a split between people.

- MPG defaults to 20 (2018 Toyota Tacoma SR5) and is remembered on the device.
- Gas price defaults to the AAA Dallas metro average for regular. A GitHub Action
  (`.github/workflows/update-gas.yml`) refreshes `gas.json` every morning and can be
  run by hand from the Actions tab. If AAA can't be reached, the last good price stays.
