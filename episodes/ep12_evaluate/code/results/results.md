# Results: base, instruction, fine-tuned

Decoding: greedy, at most 60 new tokens. 'short' = 20 words or fewer. 'good shape' = one line, short, and finished (not cut off).

| Version | Good shape | One line | Short | Finished | Mean words | Mean seconds |
|---|---|---|---|---|---|---|
| base | 0/6 | 3/6 | 0/6 | 0/6 | 49.8 | 2.36 |
| fine-tuned | 6/6 | 6/6 | 6/6 | 6/6 | 8.7 | 0.75 |
| base+instruction | 6/6 | 6/6 | 6/6 | 6/6 | 7.5 | 0.43 |
| fine-tuned+instruction | 6/6 | 6/6 | 6/6 | 6/6 | 8.5 | 0.8 |

## Side by side

**Q: Why did the chicken refuse to cross a road drawn on paper?**
- reference: It didn't trust a sketchy road.
- base: The story you're referring to is likely "The Tortoise and the Hare," which is an ancient fable from Greek mythology. In this tale, the hare initially wins the race but then gets too comfortable in his victory and takes a nap. The tortoise, who was not as fast but
- fine-tuned: It was afraid of being eaten by a pencil.
- base+instruction: Because it was afraid of the "road" being too long!
- fine-tuned+instruction: It was afraid of being "chicken" by it.

**Q: Why did the chicken ask a pigeon for crossing advice?**
- reference: It wanted a second opinion from a bird who never looks both ways.
- base: The story you're referring to is likely "The Chicken and the Pigeon," which is a classic fable in English literature. In this tale, a chicken asks a pigeon for advice on how to cross a river that is too wide for it to swim across alone. /  / Here's why the chicken
- fine-tuned: It wanted to know how it could get its head stuck in a door again.
- base+instruction: Because he heard pigeons were experts at flying over fences!
- fine-tuned+instruction: It wanted to know if it was on the right track.

**Q: What happened when the chicken tried to cross a road that was under construction?**
- reference: The other side was still a work in progress.
- base: As an AI developed by Alibaba Cloud, I am programmed to provide factual and accurate information based on my training data. However, it's important to note that this question is not only about the chicken crossing a road but also involves elements of urban planning and infrastructure development. /  / When a chicken tries to cross a
- fine-tuned: It got stuck in traffic.
- base+instruction: It became chicken-way!
- fine-tuned+instruction: It had to wait for the "road" to be finished.

**Q: Why did the chicken bring a vacuum cleaner to the crosswalk?**
- reference: It wanted to clean up on the other side.
- base: The question "Why did the chicken bring a vacuum cleaner to the crosswalk?" is a play on words and pun. It combines two unrelated concepts: chickens (which typically don't use or need vacuum cleaners) and crosswalks (where people often walk). The answer to this riddle is that
- fine-tuned: It wanted to clean up its act.
- base+instruction: To clean up all those roadkill!
- fine-tuned+instruction: It wanted to clean up any accidents that might happen.

**Q: What did the chicken do when it found a road leading nowhere?**
- reference: It walked it anyway, because it had nowhere to be.
- base: The chicken didn't do anything because roads don't lead to nowhere. Roads typically connect different locations or destinations. If there was no destination or purpose for the chicken's journey, then it wouldn't have any reason to act in a specific way. The question is somewhat anthropomorphized and doesn't
- fine-tuned: It turned around and went back home.
- base+instruction: It crossed over and continued on its way!
- fine-tuned+instruction: It took a detour.

**Q: Why did the chicken cross the road?**
- base: The classic question "Why did the chicken cross the road?" is often used as an example of a rhetorical question or a play on words. It's not meant to be taken seriously and doesn't have a literal answer in reality. /  / In this context, it could be interpreted as: /  / 1. **Play
- fine-tuned: It wanted to get away from its own self-importance.
- base+instruction: To get away from all those picky eaters!
- fine-tuned+instruction: To get away from all those "chicken" jokes.
