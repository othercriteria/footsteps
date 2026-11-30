#import "../../playtest/kit.typ": cell, size
#set document(title: "Footsteps · Three floor readings")
#set page(paper: "us-letter", margin: 19mm)
#set text(font: "Libertinus Serif", size: 12pt)
#let card(key, face, bag) = [
  #text(size: 20pt, weight: "bold")[Footsteps · Floor #key]
  #v(5mm)
  The movement ballot just passed. The marker moved east from START to the tile marked HERE. All four players are still in the game. EXIT is three squares east of the marker. There are #bag tiles in the bag. Existing tiles stay fixed. The floor can grow in any direction.
  #v(8mm)
  #grid(columns: (size,) * 5, gutter: 0pt,
    cell(255, name: "START"), cell(42, name: "HERE"), cell(face, show-id: false),
    box(width: size, height: size), cell(255, name: "EXIT"))
  #v(7mm)
  #text(size: 10pt)[Bars lead out. Triangles admit a step from the neighboring square. An empty square can be built on under the usual placement rule.]
  #v(8mm)
  Does the current rulebook award a winner at this moment? If so, who?
  #v(8mm)
  #line(length: 100%, stroke: .5pt)
  #v(5mm)
  Is there any legal sequence of future builds, proposals and ballots that reaches EXIT? Show a route or point to the printed edges that rule it out. Suppose future draws and players can help.
  #v(18mm)
  #line(length: 100%, stroke: .5pt)
  #v(5mm)
  What would you still want to do at this table? Would you prefer to continue or settle now? Why?
  #v(12mm)
  #line(length: 100%, stroke: .5pt)
  #v(6mm)
  #text(size: 10pt)[Observer: record time to first answer, edges touched, rule lookups, and any change of answer before giving feedback.]
]
#card("A", 136, 6)
#pagebreak()
#card("B", 168, 6)
#pagebreak()
#card("C", 152, 3)
