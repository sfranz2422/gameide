# Candlemate: Gemini prompts

Candlemate is chess in Gloomwick's dark. Its Wardens, doors and candlestick are Gloomwick's
own, so it needs only the pieces, a board and a few scenes of its own. Until they come, the
pieces and board are plain stand-ins drawn by the build, and the title and room are
Gloomwick's pictures.

Paste Gloomwick's style line at the start of every prompt (shown as *[the style]*):

> Dark gothic hand-painted fantasy illustration: bold black ink outlines, heavy
> shadows, rough painterly brushwork, desaturated colours (ash grey, old bone, rust
> brown, deep green-black) with deep crimson and candle-gold accents, lit by
> flickering candlelight from below, grim, moody and detailed, not cartoony, no text,
> no letters, no numbers.

For the pictures cut out of a sheet, ask for a **flat magenta (#FF00FF) background**
with clear space between the drawings. The cutting script keys the magenta out.

Download each picture as it comes and save it as raw/01.jpeg, 02 … in this order.
Use the same Gemini chat as Gloomwick's pictures if you still have it, so the style
matches.

**1. Your pieces.** WIDE (16:9), MAGENTA.
> [the style] ONE row of six chess pieces carved from old yellowed bone, evenly spaced
> with clear space between them, each standing upright and seen from the front, a
> little from above, all the same height except as chess pieces differ: a pawn, a
> knight (a horse's head), a bishop (a tall mitre with a slit), a rook (a squat tower
> with battlements), a queen (a crown of points), a king (a crown with a cross on
> top). Each must read at a glance as its chess piece, by its outline alone. Candle
> gold catching their edges. Flat magenta (#FF00FF) background.

**2. The dark's pieces.** WIDE (16:9), MAGENTA.
> [the style] The same six chess pieces in the same order and poses (pawn, knight,
> bishop, rook, queen, king), carved from black iron and charred wood, with deep
> crimson glowing in their cracks and a faint red rim of light. Each must read at a
> glance as its chess piece, by its outline alone. Evenly spaced, clear space between
> them. Flat magenta (#FF00FF) background.

**3. The board.** SQUARE (1:1).
> [the style] A chessboard seen from straight above, filling the whole picture: eight
> by eight squares of worn stone, pale bone-coloured squares and dark slate squares,
> cracked and scratched, a little wax dripped on one corner, set in a heavy frame of
> carved black wood. Perfectly flat and square, the squares all the same size, no
> pieces on it, nothing in the squares.

**4. The title.** WIDE (16:9).
> [the style] A chess game abandoned in a crypt, seen from a little above: an old
> stone chessboard on a table, a few bone and black iron pieces standing on it and
> one knocked over, a tall candle burning beside it, an empty high-backed chair
> across the table, stone arches and darkness all round. Leave the upper third quiet
> and dark for a title.

**5. The room.** WIDE (16:9).
> [the style] A dark stone chamber with a long table seen from above at the bottom of
> the picture, candles burning at both ends, cobwebs, a tall arched window with no
> light through it. Leave the middle of the picture plain and dark: a board will be
> laid over it.

Pictures 1 and 2 become `art/piece_white_<kind>.png` and `art/piece_black_<kind>.png`
(kind: pawn, knight, bishop, rook, queen, king), 3 `art/board.png`, 4 `art/title_art.png`,
5 `art/room_art.png`, cut by `cut_sheets.py` once they come.
