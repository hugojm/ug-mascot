# Design lessons (from building Boqui)

## The character is local, the tagline is tech
Boqui's iterations:
1. **Boquerón carrying S3 buckets.** It felt bolted on: the service didn't belong in the fish's world.
2. **Boquerón on a λ skewer**, a pun on the *espeto* skewer. Clever, but you had to know Lambda *and* Málaga, and it pins the mascot to one service forever.
3. **Just a boquerón.** The tech link moved into the tagline: *"the fish that swims in the cloud, not in the sea."* That was the winner.

So: draw something locals love. Put the tech in the words (the tagline, sticker captions, the shirt slogan), where it can change every year.

## Pick an icon with a silhouette
A boquerón is a simple, readable shape at 20×11 cells. Before drawing, ask whether it reads as a 2 cm black blob. Landmarks with lots of detail (cathedrals, skylines) fail this test; food and animals pass.

## The pet style
The appeal of terminal pets and pixel IDE mascots:
- Very small sprites with a dark outline and flat fills.
- A single highlight pixel in the eye, which makes the character look alive.
- Personality comes from **eye swaps** (happy ^^, sleepy –, dizzy x, shades), not from redrawing the body.
- Props around the character (bubbles, clouds, hearts, a sun), never on it.

## Jokes that land at meetups
- Local slang in a speech bubble (*"¡Quillo!"*).
- Ops pain everyone shares: a dizzy mascot with "500", asleep with "Z Z Z" (on-call), "Quillo, ¿cómo escala esto?".
- A local-pride sticker (Boqui in shades on the Costa del Sol).
- One "official" sticker with the group name in text.

## Text in pixel fonts
- Upper case only, 3×5 glyphs, 1-cell spacing.
- Accents need 2–3 empty rows above them. Draw an acute accent as a 2-pixel diagonal; a single pixel reads as a dot (Ė).
- A comma needs a descender, or it reads as a slash or a full stop.
- Speech-bubble lines need a 9-cell pitch (5 for the glyph, plus accent room).

## Merch colour
Pick the shirt colour from the group logo, not from the mascot. Boqui's shirt is black with white text and the logo's purple (`#9883FD`) as the accent; a dark mascot then needs a 1-cell white outline.
