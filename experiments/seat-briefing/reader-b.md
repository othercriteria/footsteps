### Player briefing

You control one seat and share one marker with the whole table. **Blue wins when the marker enters EXIT**, whoever built, proposed or voted for the move. Red wins if the marker falls too far behind, the final attempt fails, or the last Blue is removed. You share your team’s result even if eliminated. Blue knows its own role and the starting counts. Red knows every seat’s role.

**On your build**, draw two, place one held tile, then return one remaining tile to the bag. You can use an old or newly drawn tile for either choice. Place on an empty square beside START or an ordinary tile. EXIT alone cannot anchor a placement. Choose its orientation before committing. A placement can be legal even if nobody can step onto it. The marker stays where it is.

**On movement**, the builder can stay or propose a one-square step onto any placed tile, including EXIT. Check both ends in the direction of travel. For an eastward step the current tile must allow exit east and the destination must allow entry from the west. The reverse trip has its own requirements. North increases `y`. A stay skips voting. For a proposed step, every living seat votes. Yes moves the marker and No keeps it here. The builder’s ballot decides a tie.

**Count from the marker’s actual landing square.** After ordinary movement, reaching EXIT wins immediately for Blue. Otherwise add the horizontal and vertical gaps to EXIT. If their sum exceeds the tiles left in the bag, Red wins immediately. Equality keeps play alive. The post-build bag count tells you how many movement chances remain *after this one*. If the gap equals that count after movement, Blue must close the gap on every remaining chance.

**With one tile in the bag at the start of a turn**, skip building. If the marker cannot step directly onto EXIT, Red wins immediately. Otherwise the builder can propose EXIT or stay. Blue needs the proposal and its approval. A stay or rejection ends the game for Red.

**On nominations**, start with the next living seat after the builder and go around once, builder last. Pass or name another living seat. Each nomination gets an immediate vote. Yes removes that player. Ties keep them. The nominee can vote. Eliminated roles stay hidden. Play continues with a Red majority or with every Red eliminated, provided a Blue survives and play has not otherwise ended. The next living seat after the builder builds next.

**Use your clock.** At each prompt take one offered action. Inspect held rotations or preview a placement when it helps resolve the next edge. Check a public claim against a specific placement, proposal or revealed ballot. Remarks are public and promises are optional. A missed vote counts as No, a missed proposal as stay and a missed nomination as pass. A missed required placement or return is chosen at random.

**Playing your role.** As Blue, look one step beyond the proposed landing. A tile can admit the marker yet offer no exit toward the goal. As Red, compare the outcomes of approval and rejection before voting. Sometimes keeping the marker still wins on distance immediately. For either role, when the next turn will be the final attempt, consider who would become builder after a removal.

### Diagnostic questions

- EXIT is `(0,0)`. The marker is at `(-2,-1)` with two bag tiles after building. An eastward step is on the ballot. **Yes** leaves distance two and play continues to nominations. **No**, if it prevails, leaves distance three and Red wins immediately.
- An eastward step from the current tile into the new tile is legal. Can you return west next turn? **Check again.** The new tile needs a westward exit and the original tile an eastward entrance.
- A four-seat ballot splits 2–2. **Movement** follows the builder’s ballot, even if they voted against their own proposal. **Removal** fails regardless of how the builder voted.
- An ordinary turn ends adjacent to EXIT with one bag tile left. Does the current builder decide the final step immediately? **No.** Resolve nominations first. The next living builder gets the choice if the directed edge exists.
- Your placement preview asks whether a marker *on a named neighboring tile* could enter the proposed square. Must the actual marker be there? **No.** Answer the edge question for that neighbor and the location question separately. A blocked edge can be a correct answer.
