# ch015-ch018: storyboard audit against the novel

Checked by Claude on 2026-12-29. Every panel of the four storyboards was compared with `source/chapters/ch023.txt` to `ch026.txt`, and with what the finished pages of ch001-ch014 already tell the reader. No storyboard was changed.

This replaces the ch015-ch018 rows of `docs/elision-audit.md`. That audit called these chapters done, and said that nothing important was missing from ch016. By the current rules, both were wrong.

**How to read it**

- Panels are written page.panel, and `Lnn` is a line in the source file.
- **MUST**: a joke, argument or plot point is lost, or a new reader can't follow. **SHOULD**: clearly better in the novel's words. **CUT**: the caption only says what the picture shows.
- Quotations are the novel's words, for restoring as they are. Uriel's typos in the source ("SPIRITTUAL", "APPROXIMATELLY") should be corrected.

## Summary

| Chapter | Words now / in the novel | Verdict | Pages now | Suggested |
| --- | --- | --- | --- | --- |
| ch015 | 876 / 3,112 | The plot is there. Ngo's history, the legal trap and the reason for the dream trick are not | 14 | 20 |
| ch016 | 378 / 1,669 | The thinnest of the four. Its running joke has no setup, and Ana's plan is never explained | 11 | 15 |
| ch017 | 949 / 2,184 | Good jokes lost their punchlines, and one reordered passage no longer makes sense | 12 | 19 |
| ch018 | 797 / 2,684 | The radio transcript and Uriel's announcements are cut to samples | 14 | 21 |

The page counts are estimates. Measure with `plan_page.py` before fixing them.

**Fix these ten first**

1. ch017 3.3: the punchline "AND I WILL KILL YOU" is missing.
2. ch017 p7-p8: Thamiel's plan was moved, so Sohu's "how do we prevent that?" now points at the wrong thing.
3. ch017 7.3: Sohu asks about "your reservoir of divine light" before Uriel has told her that he has one.
4. ch016 1.3 and 2.5: "Mohammed goes to mountain" is a punchline without its setup.
5. ch016 1.3: nothing says that Ana speaks the Name in order to be detected.
6. ch016 10.2: Sarah vanishes from a bag that we haven’t seen her in since ch012, and "the conspirators" are nobody.
7. ch015 p8: the step that leads to the "stupidest thing" is missing.
8. ch015 9.2: the bait that makes Ngo sit through the dream is missing.
9. ch018 p10: "Nothing is wrong" has lost the exchange that makes it a double meaning.
10. ch018 6.1: the flag joke has lost the question that it answers.

## Points that apply to all four

**The refrain.** "Something was horribly wrong" is the spine of ch015, and it carries over into ch016 as Ana walks in. The novel uses it nine times in ch015. The storyboard has it three times (1.1, 1.2 and 2.5), and ch016 doesn't have it at all. Restore it where the novel has it, always in the same lettering, so that the reader starts to wait for it:

- ch015: the cell (L13-L14), banging on the door (L19-L20), the motto (L33-L34), the conference room (L36: "The sense that something was horribly wrong got stronger. The guards could feel it too. I could tell."), and the decision (L72-L74: "but something was terribly wrong and I needed to get out of here").
- ch016: 4.4 ("and something was terribly wrong") and 6.2 ("Something was horribly wrong, and Malia Ngo was that something. Ana ran.").

**Places and dates.** ch001, ch003, ch010, ch013 and ch014 open with one. None of these four does.

- ch015 1.1: "May 11, 2017. Ione, California."
- ch016 1.1: "May 11-12, 2017", which tells the reader that this is the same night as ch015, seen from Ana's side.
- ch017 2.1: "October 11, 1990. Gulf of Mexico." MUST: the story jumps back 27 years, to the morning after ch014.

**Epigraphs.** ch004, ch005 and ch011 kept theirs. SHOULD, for the same treatment: ch015 (kingjamesprogramming) and ch016 ("Rebels Of The Sacred Heart"). ch018 has one of its two.

**Thoughts.** Aaron narrates everything, including Ana's chapter ("Ana and I had debated", "I thought back at her"). His voice stays in captions. The characters' own thoughts, now in captions, should be thought balloons:

| Panel | Thought balloon |
| --- | --- |
| ch015 4.1 | "Huh, I’ve seen this person in the newspaper." |
| ch016 1.3 | The whole Mohammed and Party exchange (see below) |
| ch016 2.5 | "In America, Mohammed goes to mountain. In Soviet Russia, mountain comes to you. Or whatever." |
| ch016 3.2 | "Bingo." |
| ch016 5.4 | "Holy euphemism, that’s Director-General Malia Ngo." |
| ch016 9.3 | "The Tempestuous Name. But how?" |

"Right. She believed that one." (ch016 8.4) is Aaron's sarcasm, so it stays a caption.

**Text messages.** There are none in these chapters.

**Text that exists in the scene.** Uriel's announcements in ch018 are written on things, but the storyboard has them as balloons from off the panel. See ch018 p2. Radio speech in ch018 needs one consistent radio balloon.

## ch015 (Chapter 14: Cruelty Has A Human Heart)

**p1-p3: the cell and the corridors**

- 1.2, MUST. How he got here (L9): "I’d tried to fight UNSONG and failed miserably. They’d seized me and presumably my computer too, driven goodness knows how many hours with me in the back of a black van, then deposited me in a cell somewhere." His last page was in ch011. "I was in an UNSONG cell" alone isn't enough.
- 1.3, SHOULD. Finish the comparison (L11): "...and you kept thinking maybe you had some rare heart disease that was going to kill you any moment now."
- 1.4, SHOULD. "No chance UNSONG was going to forget that." (L12)
- After 1.4, SHOULD. "to be fair my standards had been set by the sort of rooms I could rent for minimum wage in the Bay Area" (L13). It's the only joke in the cell, and the bare room is already drawn.
- 2.5, MUST. He winces at his name and nothing says why (L23): "Kabbalists are notoriously fussy about who knows their true name... there’s still just something that feels very careless about letting your enemies have such an important word." Give the wince its own panel, then the nod.
- 2.4, SHOULD. "Please come peacefully or we will have to take measures to enforce compliance." Then "He didn’t say it in a nasty way, though. I kind of liked the guy." The second line needs the first.
- 3.1, MUST. The joke has been flattened (L30): "I tried to remember exactly how effective the Amnestic Name was and ironically came up blank. And what about the Confounding Name? I couldn’t remember." Neither Name has been seen before, so the wording has to carry it. Before that, SHOULD: "The idea of a secret UNSONG black site somewhere sounded like it was out of Erica’s paranoid anti-government screeds." (L27)
- 3.2, SHOULD. The emblem is described as "a plain globe with a wreath". The novel has an aleph on the United Nations globe. Letter the motto around it with the lettering tool, and keep "There were deep kabbalistic depths in that phrase, but I didn’t have the energy to think about them, because something was horribly wrong."

**p4: Malia Ngo**

- 4.2, MUST. "they thought this was the most important thing happening in the world at this moment. Which of course it was." (L44) The reminder of the Vital Name is good. Keep it.
- 4.3, MUST: a new page. This is the first time that the book introduces its main antagonist, and one caption covers L47-L48. Restore:
  - the predecessor who went after gangs with "decapitation strikes", and why that failed: "most unauthorized Name use was by ordinary non-Mafia people who talked to each other online"
  - Ngo's "scorched-earth approach that won her dozens of powerful enemies – all of whom were carefully outmanuevered" (correct the spelling)
  - profits up "about 300%", and "pirated Names becoming a hundred times harder to find couldn’t have hurt either"
  - "She scared a lot of people, and I’d always thought it was a deliberate attempt to play the bully in order to compensate for her unthreatening appearance."
- 5.2, MUST. The answer to that last line has been reworded and lost its rhythm (L49): "Now she seemed just the opposite. She wasn’t trying to look scary. She was doing everything she could not to. And it wasn’t enough."

**p5-p6: the questions**

- 5.1 and 5.4, SHOULD. Her politeness is the menace, so keep her full speech (L50), including "you’re probably laboring under the misapprehension that I am here to hurt you" and "Nod if you understand." His nod then has a cause.
- 6.1, MUST. The law is missing (L55): "The Keller-Stern Act of 1988 states that anyone who discovers a Divine Name of potential military value is legally obligated to turn it over... Most people aren’t aware of the Act, and we have no interest in punishing them for refusing to follow a law they never heard of. But now you know." Without it her question isn't a trap, and his "No" isn't a crime. The novel says "Teller-Smith" once here. Use "Smith-Teller".
- 6.2, MUST. "I felt like she would know if I lied" (L56), and why he says no more (L58): "the truth – that I’d known the Vital Name and forgotten it – would be neither believable nor welcome." SHOULD: "I would just be in a perfectly normal government black site and everything would be fine."

**p7-p8: the options and the sages**

- 7.1-7.3, MUST. Say what he's choosing between (L63): "I ran through a host of scenarios. I tell the Director-General that I knew the Name and forgot it. She doesn’t believe me and tries to torture it out of me. She doesn’t believe me and tries to torture the Name out of Ana. She does believe me and tries to dissect my brain to get it. She goes to an error correction specialist, fixes the Name, and takes over the world, and I’m still alive to see it." The Ana line has no panel at all, and it's his real fear.
- 8.1, SHOULD. "they were constantly breaking out of prison by one miracle or another" (L69) sets up all three stories.
- 8.3, SHOULD. The story needs its middle: "God helped him craft a plausible alibi for each; when the plausible alibis didn’t work, the prophet Elijah appeared..."
- 8.4, MUST. The step between the sages and the plan is missing (L70-L74): "So miraculously breaking out of prison is the sort of thing kabbalists are expected to be able to do, and I daydream a lot, and a long time ago I had come up with a fantasy about the sort of thing I would do if I were ever trapped in a prison, and this was by far the stupidest thing I had ever done, but something was terribly wrong and I needed to get out of here."
- p8 is already the fullest page. Give the sages two pages.

**p9-p10: the dream**

- 9.1, MUST. Why does he tell her about the computer? (L76-L78) "I knew the moment I said it that Malia Ngo didn’t believe me... I gave up an advantage, threw out a morsel I was sure Ngo wanted." And "at least she knew it was an interesting lie."
- 9.2, MUST. The bait itself (L80): "Full of bizarre imagery. It was only this weird sixth sense that helped me understand any of it at all. If I told you, it would just sound like random noise." It's why she sits through what follows. She then orders "Tell me the dream" (L82), which is also missing.
- 9.2, SHOULD. "something to add to my ‘I am an idiot’ file right next to speaking the Moon-Finding Name aloud" (L81).
- p9 and p10, MUST. Use the novel's exact words for every line of the dream. It's a cipher: dog, sex, tree are dalet, samech, tav. Shortening it can break the code, and readers will check. Restore "And Zeus saw this... as punishment", "you know, the killer whale", and "but it didn’t save him".

**p11-p12: how it works**

- p11, MUST. Four conditions are squeezed into two captions. Give each its own (L94-L97), with its example: "you can’t turn “Hello how are you” into the Tetragrammaton by declaring on the spot that “Hello” equals yud, “How” equals hay, and so on."
- 11.4, SHOULD. "I was the one who broke NEHEMOTH, I was the one who taught the Singers’ cryptographers half the things they knew, I could see possibilities that everyone else would have thought insane." (L90) NEHEMOTH pays off ch005.
- 12.1, MUST. A new reader needs the letters, not only the idea. Show them on the figures: dog = dalet, sex = samech, tree = tav; Zeus = zayin, making = mem, river = resh. ch008 p9-p10 already explain the method, with ROS-AILE as a Roman sitting with a lantern, so one short reminder is enough. Reuse the look of those pages.
- 12.3, CUT. "Ngo was starting to look very dubious now." Her face and her hand show it.

**p13-p14: the vanishing**

- 13.2, SHOULD. "A horror. Ana Thurmond was in this place." (L104)
- 14.1, MUST. The callback has been paraphrased (L107): "Don’t use the Vanishing Name, I had said during choir practice, unless you are in a situation where it is absolutely vital to your well-being and continued survival that you be accosted by a different band of hooligans than the ones who are currently accosting you. Right now, being accosted by a different band of hooligans was my heart’s fondest and most desperate desire." ch002 used the same words, so it only works verbatim. If it crowds the splash, put it on 13.4 or a page of its own before the turn.
- 13.4, SHOULD. Put "But to Malia Ngo, I said only:" (L105) before his "Neptune."
- The vanishing has to stay on an even (left-hand) page.

## ch016 (Chapter 15: O Where Shall I Hide My Face?)

**p1-p2: the trap for the van**

- 1.1, MUST. "Bay Arians" needs its joke (L17-L18): "Ana and I had debated multiple demonyms, including Bay Arean and Bay Aryan, before deciding we were more heretical than warlike, and definitely not the master race". And finish the insult: "inhabited by people who, while not exactly dead, could hardly be called living."
- 1.2, CUT nothing. Keep the "secret detention facility" joke, in the novel's words: "although she supposed that was what made it a secret detention facility."
- 1.3, MUST. The setup (L22-L26): "What was the saying? If Mohammed cannot go to the mountain, the mountain must come to Mohammed? No, not that one. The other one. “In America, you can always find a party. In Soviet Russia, Party can always find you!”" Without it, 2.5 is gibberish.
- 1.3, MUST. What the Name is for (L28): "New enough that the theonomics were still guarding it closely, but old enough that it had leaked to a few singer groups and the UNSONG sentinels were listening for it. Chosen to lure the dragon from its den." Give this its own panel.
- 2.1, MUST. Why she can't just get in (L30): "she couldn’t just open the door of the van and walk in; there was still someone inside and he might notice the doors opening of their own accord." And the rule that the rest of the chapter runs on: "starting any other Names would break her invisibility".
- 2.4-2.5, SHOULD. "some chocolate frosted donuts" and "decided to think of a better plan" (L32).

**p3-p4: the hillside**

- 3.1-3.2, MUST. We never learn that she repeated the trick (L36): "Sure enough, back came her friends in the white van. More fruitless ground-combing. Back in the van again. But this time, she was higher than the hills and could see for miles." At present a van drives into a hill for no reason. Add a panel of the officers searching again, seen from above.
- 3.3, CUT, optional. "Ana Thurmond started walking on air" says what the picture shows, but it's also the joke. Either choice is fine.
- 4.1, SHOULD. "Such the regrets of a heroine." (L39) sets up the Comet King's donuts.
- 4.4, MUST. The refrain (above), then "It was heavy and oppressive, like a heartbeat slightly out of rhythm, but also not like that at all." And "For lack of any better form of navigation, she followed the wrongness." (L43), which explains why she walks toward Ngo.

**p5-p6: Ngo**

- 5.1-5.2 and ch015 13.1-13.2, MUST. They're the same moment, but the words differ: ch015 has "[Aaron. I’ve come to save you...]" and "[Ana? I can take care...]", and ch016 has "[Aaron? ...]" and "[Ana! ...]". The novel isn't consistent either. Pick one version and use it in both, so that readers recognize the scene.
- 5.3, MUST. "And then she felt my mental trace suddenly vanish from her mind." (L46) The storyboard changed "my" to "his", which breaks Aaron's narration.
- 6.2-6.3, MUST. A reader who remembers ch002 and ch011 will ask why she doesn't just vanish (L52): "This would have been a good time for Ana to use the Vanishing Name, except that starting it would break whatever was left of her invisibility, and whatever advantage she had came from nobody but Ngo being able to see her."
- 6.4, SHOULD. "Several officers – soldiers – let’s stick with goons –" (L53).

**p7-p9: the escape**

- 7.1, SHOULD. "No soldier, she." The rest of that sentence is in the picture.
- 7.3, SHOULD. "then hit the lever his presence was lampshading" (L54). Show the lever.
- 8.1, SHOULD. "Ngo, a quick learner after her firearm mishap, used the Fulminant Name." The joke is in the middle.
- 8.2, MUST. Her words echo ch015 5.1, and that's the point (L59): "I won’t hurt you! I know you won’t believe me, but we’re on the same side. This is important, I swear! Please, I just want to talk!"
- 9.1, SHOULD. A new reader sees a glow and doesn't know the stakes (L63): "it was anybody’s guess whether the Director-General could hit from this distance, and though the Name was rarely fatal, it would certainly knock her out long enough to be captured."
- p9 leaves the wind unexplained, as the novel does. Keep it that way.

**p10-p11: Oakland and the bridge**

- 10.2, MUST. Sarah was last seen in ch012, in Ana's bag. Show the laptop in the open backpack at 2.4 or 4.1, or its loss means nothing.
- 10.3, MUST. Who are "the conspirators"? (L69) "And someone else, someone who could seize Sarah from underneath UNSONG’s nose, was manipulating her in a way she didn’t much like."
- 10.4, SHOULD. "If she hadn’t already been a fugitive, she was one now. Director-General Malia Ngo herself had seen her". Keep "the Untied States". It isn't a typo.
- 10.1, CUT to "for a few hours". The bed and her face show the rest.
- 11.2, SHOULD. "its emotions – if it had them – as inscrutable as ever" (L71).
- 11.3: the ending is right as it is. For a reader who has forgotten ch013's opening, the walk before it (L70: the hills, the lake, the harbor, the barricades and guard towers) shows that people aren't allowed there. One more page of silent walking would help.

## ch017 (Chapter 16: If Perchance With Iron Power...)

**p1: the starfish.** MUST: two pages.

- 1.1, MUST. The old man is answering something that we don't hear (L3): the child "says that these starfish are stuck on land at low tide. They can’t survive out of water, so he’s throwing them back in the ocean to save them." Then the full reply: "And there are thousands of beaches all around the world. And this same thing happens at high tide day after day, forever."
- 1.3, MUST. The joke is the engineering, and it's gone (L4): "Moving the moon would take immense energy, but the Wrathful Name has the power of a hydrogen bomb and can be written on a piece of paper weighing only a fraction of a gram. The Saturn V has a payload of about ten thousand kilograms, so perhaps twenty million instances of the Wrathful Name…hmmmmmm…no, it still wouldn’t be enough. We’d need a better rocket. Perhaps if you could combine a methane/LOX full-flow system with a prayer invoking the Kinetic Name…"
- 1.4, MUST. A footman steals a napkin, and nothing says why (L5): "An enterprising member of the household staff pocketed the napkin and sold it to Celestial Virgin for an undisclosed sum; the Comet King’s partially-completed sketch became the basis of all modern rocketry."
- SHOULD. This is a page from Sohu's book, not Aaron talking. Give its captions their own look, such as a printed page. Otherwise "I remember when I told the Comet King" sounds like Aaron until the last line.

**p2-p3: the present**

- 2.2, SHOULD. "I HAVE BEEN BUSY ALL MORNING TRYING TO PREVENT THE ICEBERGS FROM DISRUPTING SHIPPING LANES." It explains the tiny iceberg.
- 2.4, MUST. The apology is the heart of the scene, and it's cut (L15): "WHEN I LET THAMIEL TORTURE YOU. IT WAS FOR…IT WAS BECAUSE…I AM SORRY. YOU DID NOT BLAME ME OR YELL AT ME. YOU TRUSTED ME... IT WAS VERY STRANGE." It also reminds the reader what happened in ch014.
- 3.1, SHOULD. She has to ask twice: "Uriel! The things all over my skin!" Then "SO I THOUGHT I WOULD DO THAT FOR YOU."
- After 3.1, MUST. "UM. THE WELTS WILL FADE IN A FEW DAYS." / "That wasn’t what I meant! When I said not to let me die!" (L19-L20)
- 3.3, MUST. "IF YOU EVER FEEL LIKE DYING, LET ME KNOW AND I WILL KILL YOU. THAT IS ACTUALLY MUCH EASIER THAN GRANTING IMMORTALITY."
- 3.4, MUST. He answers a question that she never asks (L26): "Is this going to do something horrible like I’m going to grow older and older until I become shriveled and tiny and turn into a grasshopper?"
- 3.5, SHOULD. "YES. IT IS A VERY GOOD IMMORTALITY RITUAL." It delays the page turn by one beat. Keep the turn into p4.

**p4-p5: take it back**

- After 4.3, MUST. The best exchange in the chapter is missing (L39-L41): "WHAT DO YOU MEAN, TAKE IT BACK? YOU WANT TO GROW OLD AND DIE?" / "Yes!" / "Wait! I mean, no! Not now!" / "But yes! Eventually!" / "I DON’T SEE WHY YOU SHOULD WANT TO AGE. YOU WOULD BECOME OLD AND SENILE AND PROBABLY TERRIBLE AT REMEMBERING KABBALAH."
- 5.1, MUST. The joke is that the sentence never ends. Use all of it (L43), and let it fill the panel.
- 5.3, SHOULD. "Oh god oh god oh god I’m going to be eight years old forever".
- Before 5.4, MUST. "POSSIBLY I COULD MANUALLY INCREMENT YOUR AGE ON EACH BIRTHDAY. IT WOULD BE VERY INELEGANT, BUT…" / "Possibly?" (L53-L55) It's a fact about her, as well as a joke.
- 5.4, SHOULD. "It’s…okay. You…didn’t know…you…tried to help, I guess." / "YOU SEEMED SO SCARED." / "I was!" / "I WANTED TO HELP. I FELT BAD THAT I DID NOT SAVE YOU." The last line leads to her question on p6.

**p6-p8: why the world is ending.** MUST: put it back in the novel's order (L62-L94).

- 6.1, MUST. "You said you could have killed him." It reminds us of ch014. Then the puberty joke: "EIGHT YEARS OLD IS NOT A BAD AGE. I HAVE TO LISTEN TO EVERYONE’S PRAYERS, AND THEY BECOME REALLY WEIRD ONCE PEOPLE HIT PUBERTY." / "Why, Uriel? Why?"
- After 6.2, MUST. "And why is the world going to end if you kill Thamiel?" The next two pages answer this question, and nobody asks it.
- 6.3, MUST. It starts in the middle. Add "A LONG TIME AGO THERE WAS A WAR IN HEAVEN."
- 6.4, MUST. "WHEN THE DIVINE LIGHT ENTERED THE UNIVERSE I CHANNELED IT INTO A RESERVOIR SO THAT IT DID NOT INTERFERE WITH THE CLOCKWORK." Without it, 7.3 has no setup. The only earlier hint is "his reserves of mystical energy" in ch008 p3.
- 7.2, MUST. "SCIENCE AND MATHEMATICS STILL WORK, AND THE SUPERNATURAL IS LIMITED TO A FRACTION OF ITS TRUE POWER. BUT IT REQUIRES A CONSTANT INFUSION OF DIVINE LIGHT TO MAINTAIN EVEN THIS LIMITED FUNCTIONALITY." This is why the reservoir runs down.
- 7.3 to 8.2, MUST. The novel's order is: the reservoir runs out in fifty years, Thamiel's plan, "What happens when it collapses?", the end of the world, "Oh. So how do we prevent that?" The storyboard puts Thamiel's plan after the end of the world, so "that" now means his plan. Move 8.1 before 7.4. Include "IT IS IMPOSSIBLE TO KILL HIM PERMANENTLY. HE IS A FACET OF GOD."
- 8.3, MUST. "HE IS THE LEFT HAND OF GOD" has been joined to "I AM NOT SURE THAT WE DO", but it answers a different line. Restore L80-L83: "Can’t you repair the machine?..." / "NO. I HAVE SPENT AEONS OF SUBJECTIVE TIME CONSIDERING THESE POSSIBILITIES..." / "So kill him with the divine light, then do it before he recoalesces." / "HE IS THE LEFT HAND OF GOD. THERE ARE MANY THINGS HE CAN DO WITHOUT A CORPOREAL BODY."
- 8.5, MUST. "Before then" has nothing to refer to. Add her line (L88): "So what? So you’re just going to hang around for fifty years until you run out of charge, your machine goes dead, and Thamiel takes over the universe?"
- 8.6, MUST. Why she calls it fair (L92): "Waiting for him to come in and solve every problem has always worked in the past."

**p9-p12: faith**

- p9 is close to the novel and works. Keep it.
- 10.2, MUST. Split it. Her "What? Out with it." and his "I HAVE DONE MANY INTERESTING THINGS. UM." / "What?" are the comic timing (L98-L100). Finish with "HIS ROLE SEEMS TO BE ENTIRELY ONTOLOGICAL."
- 11.1-11.2, MUST. Two separate jokes became one speech. Go back to question, answer, question, answer (L104-L107), then restore the third (L108-L109): "You won against Thamiel! That was a miracle!" / "UM. THE SEPHIROT WERE INVOLVED. THOSE ARE SORT OF A PART OF GOD. BUT THEY WERE NOT IN A VERY ACTIVE ROLE. THEY MOSTLY JUST SAT THERE AS I REWROTE THEM."
- 11.1, cold reader. Metatron hasn't been mentioned in ch001-ch014. "A VOICE OF GOD WHO NEVER TALKS" explains him, but only if it comes straight after her question. San Francisco was in ch013.
- 11.3, MUST. Use the whole speech (L111), including "THE STRUCTURE CONTINUES TO ITS PREORDAINED CONCLUSION." It's the chapter's argument, so give it a page.
- 12.3, SHOULD. "Book of Lamentations, 3:24." The word "Book" sets up "THEIR BOOK".
- 12.5, MUST. The order is reversed, and the setup is gone (L122): "All right then. You’re going to teach me kabbalah. But I’m going to teach you to have faith. How do to knock-knock jokes properly and how to have faith. That’s what I’m going to teach you." Correct "do to" to "to do".
- Ending: "Sohu said nothing. Uriel turned away and went back to running the universe." SHOULD: a last silent panel. No caption needed.

## ch018 (Interlude ז: Man On The Sphere)

**p1-p3: the Long March.** MUST: at least two more pages.

- 1.1, MUST. "March 1969 was more like this" replaces the joke with a pointer (L12): "March 1969 had been more like one of those Biblical angels with four lion heads and four lamb heads and a couple dragon heads for good measure, all spinning within a gigantic flaming wheel, and if you met its gaze for too long then you died." The picture is a metaphor, so the words stay.
- 1.2, SHOULD. "Some people who had started off middle-aged ended the month with gray hair and soft, infinitely sorrowful voices. Others seemed to have grown younger." (L14)
- 1.3, MUST. "There was a week when the weather stopped, and it was an even twenty-two degrees Celsius across the entire planet." Then letter the message into the sky itself, not as a sound effect. SHOULD: "All animal cries were replaced by discordant buzzing sounds."
- 1.4, SHOULD. "days repeated dozens of times or weeks that happened backwards, or moments when timelessness had briefly encroached on time".
- Before 2.1, MUST. Without this, a pumpkin just talks (L15): "The bizarre communiques from the archangel Uriel had become an accepted feature of daily life. Sometimes they would appear in the sky, or writ in blood on the surface of the moon, or spoken in unexpected phone calls to world leaders with unlisted numbers, or spotted on vegetables that had grown to enormous size. The news was rarely good."
- p2 and p3, MUST. Print all six announcements in full (L16-L22). The bureaucratic padding is the joke. Missing now:
  - the number eight: "PLEASE DO NOT PERFORM ANY CALCULATIONS THAT REQUIRE THE NUMBER EIGHT DURING THAT TIME" and "ESPECIALLY IF THEY INCLUDE THE NUMBER EIGHT"
  - the bones: "AND TO PERFORM AT THE SAME HIGH STANDARDS AS THE OLD TWO HUNDRED SIX BONE SYSTEM" and "IF YOU THINK YOU HAVE A NEW SKELETAL DISEASE, PLEASE CONSULT YOUR DOCTOR"
  - Taiwan: the list that grows until it covers "ALL PARTS OF CHINA WITHIN ONE THOUSAND MILES OF A COAST"
  - the moral arc: its last line, "WE APOLOGIZE FOR THE INCONVENIENCE." It repeats the Taiwan message, and that's the punchline
  - the livestock: "THE GALL BLADDER", "ALL NUMBERS BETWEEN 405,668,922 AND 407,215,810", "ALL DRAVIDIAN LANGUAGES EXCEPT TELUGU", "THE CRESCENT MOON", "AMETHYST", and "THE SYSTEM WILL REGAIN TEMPORARY STABILITY AFTER THE CURRENT ROUND OF CHANGES"
- p2 and p3, SHOULD. Put each message where it was found: carved in the pumpkin, raised on the cow. Add a readable Uriel plaque where the surface is too small. The phone call is the one that should be a voice.
- 3.2, MUST. "Seventy-one days after the chaos had begun, a message from Uriel appeared in raised welts on the skin of all of the livestock in the world" (L21). The picture has one cow.
- After 3.3, MUST. The cost (L24): "Things weren’t back to normal. Not by a long shot." Then the depopulated areas, the technology that stopped, "The Russians were saying awful things, demons pouring forth from the ground, Yakutsk the site of a great massacre", and "The cracks in the sky had grown noticeably wider." It turns the comedy, and later chapters depend on it.
- 3.4, SHOULD. Use the whole comparison (L27-L29). "and your skin is still bubbling but it’s bubbling less" makes the breakfast line land.

**p4-p6: Apollo 11**

- 4.2, MUST. The first half of the sentence is Kennedy's (L33): "commit itself to achieving the goal, before this year is out, of landing a man on the giant crystal sphere surrounding the world, and returning him safely to Earth."
- 4.3, SHOULD. "which was working during even-numbered hours only, the eggheads hadn’t quite figured out why that was". ch002 used "eggheads" too.
- 4.4, MUST. The reason for the mission is missing (L36): "Breaking the crystal sphere had caused all these problems in the first place. If they could figure out what it was and why it was there, maybe they could fix it." Then the G word: "sounded too unscientific".
- 5.1, SHOULD. Nixon met three astronauts, and the storyboard shows two. Add Michael Collins.
- 5.3, SHOULD. The stars "projected on it in some kind of holographic manner that gave them the illusion of depth" (L39). It explains the stars under Armstrong's boots on p6.
- After 5.5, MUST. "Tranquility base here. The Eagle has landed." (L47) It's one of the most famous lines in history, and it's gone.
- 6.1, MUST. The flag joke has no question (L48): "There had been a brief debate in the Nixon White House over whether or not it was tasteful to plant the American flag on the giant crystal sphere surrounding the world." Then the full argument against, then "The argument in favor of planting the flag was, America." Put the debate on its own page, so that the splash keeps only "America" and Armstrong's words.

**p7-p10: the crack.** MUST: about three more pages.

- 7.3, MUST. "There followed a short argument over which of the two had to actually climb down into the thing. Aldrin won the argument with his very reasonable position that if Armstrong loved being first to do things so much..." (L58)
- p8 and p9, MUST. The flat radio procedure builds the dread. Restore the calls and answers (L59-L72): "Colonel Aldrin, is everything all right from your perspective?", "Cable is fixed in place", "Proceed as you see fit, Commander" (twice), "There’s no disturbance or change."
- 9.3, MUST. "Ground control to Commander Armstrong. Come in, Commander Armstrong." Ground control calls three times (L74-L78): Armstrong, then Aldrin, then Armstrong again in capitals, with silences between. It's surely a nod to "Space Oddity", so keep "Ground control".
- 10.3, SHOULD. "I never should have let him…I’m going down after him." And his plea: "Wait, what if I lower the cable back down to him, maybe if he’s down there he can grab on to…" (L88)
- 10.4, MUST. The hinge of the chapter (L90-L98). "Nothing is wrong" sounds like a report, and turns out to be a revelation:
  - "COMMANDER ARMSTRONG! COME IN, COMMANDER ARMSTRONG! IS SOMETHING WRONG?"
  - "No, Houston. Nothing is wrong."
  - "All right, we’re going to get Colonel Aldrin to lower down the cable for you and…"
  - "No, Houston. Literally. Nothing is wrong. Nothing."
  - "Commander Armstrong, is everything okay?"
  - "Exactly, Houston. Everything is okay."

  Give it a page, and turn from it to the splash on p11.

**p11-p12: eternity**

- 11.1, SHOULD. "From within Time you can’t see any of it, but" before "when you step outside into Eternity".
- 11.2, MUST. "You really think I’m still in the crack?" comes first, as the answer to Houston's "Colonel Aldrin is lowering down the cable" (L99-L100). So 11.3 belongs before 11.2. Restore the end: "into shapes that only become apparent from a pleroma beyond any dimensions but containing the potential for all of them."
- 12.2, MUST. "Holy, holy, holy is the Lord of Hosts" comes thirteen times before it breaks down, with Houston calling "Commander Armstrong!" in between (L107-L112). Four words don't make a chant. Let it run along the ribbon and off the page.
- 12.3, SHOULD. "It’s dangling about seventy meters into the light zone. I’m not getting any indication that Commander Armstrong is going to take it." (L113)

**p13-p14: the radio**

- 13.1, SHOULD. "A ham radio is a treasure when you are ten." (L120)
- 13.3, SHOULD. "a single pure note unlike any I had ever heard before".
- 13.4, MUST. "the frequency NASA used for its communications, once upon a time", then "But what was that unearthly note?" (L122-L123). The question is what p14 answers.
- p14 is right. Keep it, and keep "End of Book 1" alone at the bottom.

## Before painting

- Keep ch015's vanishing on an even page, and check every page turn again after adding pages.
- Letter the longest pages first with `plan_page.py`: ch015 Ngo's history, ch017 the war in Heaven, ch018 the announcements.
- Update `page-script.md`, `storyboard.json` and the director briefs together. The scripts and storyboards match now, word for word.
