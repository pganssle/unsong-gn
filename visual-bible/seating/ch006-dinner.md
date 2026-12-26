# Seating chart: the Chapter 6 dinner (pages 2-11)

**Status: the project owner is happy with the seating (2026-12-25) and has left the rest of the staging to the two reviewers.** Use the 3D views for where things are, not for framing: the people come first (see `docs/review-checklist.md`). The suggested views below are only a starting point.

## The table
One long rectangular wooden table with eight chairs: three on each long side and one at each end. Nobody else is in the room. The table, chairs and people never change between pages.

```
                      NORTH (long wall, framed pictures)

                  Aaron        Ally        Bill
              +-------------------------------------+
        Ana   |                                     |   Erica    -> kitchen
      (head)  |                                     |            doorway, EAST
              +-------------------------------------+
                Pirindiel       Eli        Zoe

                      SOUTH (open side, room for wings)
   WEST: stairs and front door
```

| Seat | Person | x, y in metres | Faces | Why here |
|---|---|---|---|---|
| West end | Ana | -1.68, 0 | east | Speaks from the head of the table (p4). Can look straight at Aaron across the corner (p8). |
| North 1 | Aaron | -0.86, 0.83 | south | Ana's chair is the empty one beside him on p2. |
| North 2 | Ally | 0, 0.83 | south | Shares a book with Aaron (p4, p5). Close enough to Ana for the tug-of-war (p10). |
| North 3 | Bill | 0.86, 0.83 | south | Leans over to Ally (p2). Trades remarks with Zoe across the table (p9). |
| South 1 | Pirindiel | -0.86, -0.83 | north | Next to Ana for p9 and p10. The open side leaves room for the wings. |
| South 2 | Eli | 0, -0.83 | north | Opposite Ally, who chats with him (p2). |
| South 3 | Zoe | 0.86, -0.83 | north | Opposite Bill. |
| East end | Erica | 1.68, 0 | west | Nearest the kitchen. Her chair is empty whenever she is cooking or in the doorway. |

`visual-bible/staging/ch006-interiors/entry.py` reads this table, so keep its columns and number format. +y is north, and the origin is the middle of the table.

## The walls
Both come from the novel (Chapter 10, lines 79 and 80), and I left them out of the first version:
- **North wall:** a cloth banner with a large Hebrew yud in the middle, and a bookshelf at the east end, near the kitchen. One framed picture at the west end.
- **South wall:** two windows.
- **East wall:** the kitchen doorway. **West wall:** the front door and stairs. The stairs have a railing on both sides and turn at a landing up to an inside hallway, clear of the window. The narrowest gap behind Ana's chair is 62 cm. This is the 2026-12-26 version, in `visual-bible/staging/ch006-interiors/entry-05/`. It replaces the older staircase in `dining-13` and `dining-14` on every page. The seats and table are the same in all of them.

- **Front door:** it opens inward. Seen from inside the room, the hinges are on the right (north) and the knob is on the left. Some older 3D views show the closed door with the knob on the right, which is wrong.

## Who is there when
- **p2:** Aaron, Ally, Bill and Eli are seated. Erica is at the kitchen doorway. Zoe arrives. Ana's and Pirindiel's chairs are empty.
- **p3:** Pirindiel arrives at the front door. Ana comes down the stairs.
- **p4-p11:** all eight are present. Erica moves between her chair and the kitchen.

## The same on every page
The 3D views differ on some of these, so follow this list instead:
- **Windows:** it's a Sunday night, so they're dark blue. The light comes from the candles and lamps.
- **Always on the table:** a long white runner, two candles in low holders, and a mug at every place.
- **Pages 2-8:** a soup bowl at every place, and no plates.
- **Pages 9-11:** add plates of pasta, and the big pasta pot in the middle once Erica has put it down.
- **Books:** none until Ana hands them out on page 4. After that, Aaron and Ally share one.
- **Clothes and hair:** from the character cards. The colors of the 3D figures are only labels. Erica's shirt is plain and dark.

## Camera rules
1. Never show the whole group in a row facing the reader. For a group shot, look along the table from a corner, or over someone's shoulder.
2. Keep the camera on the **south** side of the line from Ana to Erica for most of the scene. Then Ana stays on the left and Erica on the right. Five panels look south from the north side: p7.1, p9.4 and p10.1, to show the faces of Eli, Zoe and Pirindiel, and p11.1 and p11.4, so that Erica's lines are read before Ana's. In those, Erica's end is on the left and Ana's is on the right. Don't cross the line anywhere else.
3. A long-side shot always has someone's back or profile in the foreground.

## Suggested views
| Page and panel | Camera | What it shows |
|---|---|---|
| p4.1 | Over Zoe's shoulder, looking northwest | Ana at the head, with Aaron and Ally sharing a book |
| p5.3 | High, from the southeast corner | The whole table on a diagonal, with Zoe and Erica in the foreground |
| p7.1 | Over Bill's shoulder, looking south and east | Eli across the table, with Erica in the doorway behind |
| p8.1 | Low, from beside Eli | Ana leaning over the end of the table |
| p8.3 | Over Zoe's shoulder, looking northwest | Ana and Aaron facing each other across the corner. Ally and Bill laugh beside Aaron, and Eli and Pirindiel laugh in profile or from behind |
| p9.4 | From beside Aaron, looking south | Pirindiel worried, with the wings filling the open side |
| p10.1 | Over Ally's shoulder, looking south and east | Erica leaning in, then Eli and Pirindiel |
| p11.1 | From the north side, looking south | Erica at the far left, Pirindiel charging from right to left behind the table, Ana at the far right |
| p10.3 | Low, from the east end | Ana standing on the chair, with Pirindiel rising beside her |

## Checked against the novel (Chapter 10)
- **Ana, Aaron and Ally** must be next to each other in that order. The empty chair beside Aaron is Ana's, and Aaron shares a book with Ally.
- **Ally** talks to Eli, sitting opposite, and answers Bill, the next person along.
- **The tug-of-war (p10):** Ally stands and reaches past Aaron, and Ana pulls from the head of the table. The book is right in front of Aaron, who ends up shouting at both of them.
- **Pirindiel and Erica** start at opposite ends. On p11 the angel charges the whole length of the open south side toward Erica, who is coming out of the kitchen with the cake.
- **p6:** everybody laughs except Pirindiel, who is confused.
- **p8, panel 3:** everybody laughs except Ana. **Pirindiel laughs too**, a little late and unsure, looking at the others. Aaron has a small wry smile, because it was Aaron's joke.
- **p10, panel 4:** Erica calls from the kitchen and isn't at the table.
