# Model lanes: route by the task, not by habit

Model names change every few months. Check the live model list before you copy a name from this file;
the lanes below are the stable part.

| Lane     | Use it for                                                                                       | Pick                                     |
| -------- | ------------------------------------------------------------------------------------------------ | ---------------------------------------- |
| Fast     | extraction, formatting, file searches, inventory, typo fixes, high-volume mechanical work        | the smallest current model               |
| Standard | normal multi-step work that is well scoped                                                       | the mid-size current model               |
| Deep     | security, auth, production changes, data migrations, money, architecture, incidents, root causes | the largest current model at high effort |
| Frontier | the hardest end-to-end work                                                                      | the strongest model you can get          |

Rules:

1. High-stakes signals force the deep lane at least: auth, security, production, deploys, migrations,
   secrets, payments, incidents.
2. Mechanical work drops to the fast lane. Do not spend deep-lane budget on formatting.
3. Reviews come from a different model family than the author. Same-family review misses the same things.

## Meters

Every plan has a usage meter, and a shared meter stops every session at once when it runs out. Split the
load: long or overnight work goes to a second provider with its own allowance, and timed jobs use an API
key, not your interactive login. Read the meter before you start a wave of sessions.
