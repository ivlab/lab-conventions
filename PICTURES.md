<!-- ivlab/lab-conventions DRAFT (not yet tagged). Copied verbatim into each
     lab repository by sync.py; edit it in ivlab/lab-conventions, never in a
     copy. -->

# Making pictures of our work

How the IV/LAB composes the pictures its software makes of itself: the
render goldens that tests compare against, the pictures in a README or a
tutorial, and the showcase images on a project's website that show a
technique to the people who might use it. The lab's work is visual, and
a reader judges a technique by its picture before they read a word about
it. A picture that is cropped, tiny or seen from an odd angle tells them
the technique is too.

The advice here comes from art and design (composition, figure and
ground, lighting), from perception research on how people prefer to see
3D objects, and from visualization's own guidance on figures and on 3D.
The sources are listed at the end. Anyone, a person or an AI agent,
should be able to read this page and then make, or judge, a picture.

Writing about the pictures (captions, alt text, where they go on a
page) follows [WRITING.md](WRITING.md).

**Status: a draft for Dan to correct.** Correct this page rather than
the pictures made from it.

## Two kinds of picture

A **golden** is an image a test renders and compares, so it must be
deterministic and small enough to keep in the repository (640 x 480 is
typical). A **showcase** is an image made to be looked at: on the
website, at the top of a README, in a talk. The rules below apply to
both, because goldens end up on pages too, but a showcase is held to all
of them and a golden that only a test reads may bend the ones about size
and polish. **A golden that a page shows is a showcase**, and is
composed as one.

Both are drawn by the program itself, never mocked up or painted over.
What the reader sees is what the software does.

## 1. Decide what the picture is of

Before you place a camera, finish this sentence: "This picture shows
______." The answer is the **subject**. It is usually one thing: the 3D
scatter plot, the heart in its slice, the stroke being drawn. For an
interaction technique, the subject is the technique at work: the widget
*and* the data it is acting on.

Then make the subject win:

1. **The subject is the largest thing in the frame.** Size is the
   strongest claim on the eye. As a rule of thumb, the subject's outline
   spans at least two thirds of the frame's shorter side, and nothing
   else in the picture is as big.
2. **The subject has the most contrast.** The eye goes first to what
   differs most from its surroundings, in brightness, color or size. A
   bright GUI panel beside a dim 3D view will take the eye from the
   data, whatever their sizes.
3. **Everything else supports it, and looks it.** GUI panels, legends,
   floors and toolbars are smaller and quieter than the subject, sit at
   the edge of the frame, and are left out when the picture does not
   need them. If the panel matters (the picture is about the panel
   driving the view), both are the subject and they share the frame;
   the panel still should not dwarf what it drives.
4. **Squint.** Look at the picture blurred, or as a thumbnail. Whatever
   is still visible is what the picture is about. If that is the GUI,
   the toolbar or empty floor, recompose.

## 2. Frame it

1. **Fill the frame.** Empty space around the subject is not neutral: in
   a small picture it makes the subject small. Leave a margin, about 5
   to 10 percent of the frame, and no more unless the space itself says
   something (a stroke drawn in a large empty room).
2. **Cut nothing by accident.** No part of the subject, no label, axis
   title or legend entry crosses the frame's edge or hides behind a
   panel. A deliberate crop (showing part of a petri dish so the eye
   fills in the rest, as Frankel recommends) is fine; an accidental one
   reads as a mistake.
3. **Balance the weights.** A large or dark shape on one side is heavy;
   balance it with something on the other side, or place the subject
   off center on purpose (a third of the way across is the classic
   choice) with the supporting pieces opposite it.
4. **Match the frame to where it will be shown.** A website hero or a
   slide is wide (16:9 or 3:2); a README picture can be 4:3. Compose for
   the shape it will actually have, not crop afterward.

## 3. Choose the viewpoint

1. **Use a three-quarter view for an object.** People asked to choose
   the best view of an object pick one that shows its front, side and
   top at once (Palmer, Rosch and Chase 1981, the "canonical view"), and
   avoid views where parts line up and hide each other (Blanz, Tarr and
   Bülthoff 1999). A box of 3D axes is an object too: turn it about 30
   to 40 degrees and look down on it 15 to 30 degrees, so all three axes
   and their labels can be read and the box reads as a box.
2. **Avoid accidental views.** A view in which an edge points straight
   at the camera, two features overlap exactly, or a plane is seen
   edge-on loses the 3D shape. Move the camera until none of that
   happens.
3. **Show the most.** For a volume or a dense scene, prefer the view
   that shows the most of what matters. Visualization research measures
   this as viewpoint entropy (Vázquez et al. 2001; for volumes, Bordoloi
   and Shen 2005); in practice, orbit the scene and stop where the
   features are least hidden.
4. **Anatomy uses anatomy's views.** Upright, in a standard view the
   reader knows (anterior, lateral, or an anterolateral oblique), and
   never mirrored.
5. **When the data are not spatial, show why 3D helps.** Munzner's rule
   is no unjustified 3D: depth costs occlusion and perspective
   distortion, and for abstract data it must earn its place. A picture
   of a 3D scatter plot should be taken from a view where the third axis
   visibly does something (a cluster that only separates in depth), or it
   is better shown as 2D.
6. **One camera for a set.** Pictures that show the same scene in
   different states (before and after a selection, the scatter plot and
   then parallel coordinates) use the same camera and framing, so that
   the only thing that changes is the thing being shown. A reader
   comparing two pictures should not have to undo a camera move first.

## 4. Light and color

1. **Light for shape.** A key light from above, in front and to one
   side, a dimmer fill from the other side, and a still dimmer headlight
   reveal 3D shape without glare. This is the photographer's three-point
   lighting as Halle and Meng adapted it for visualization (LightKit,
   2003, now VTK's `vtkLightKit`). A headlight alone flattens everything.
2. **A quiet background that contrasts with the subject.** Dark or
   neutral, without texture, the same across a set of pictures.
3. **Color carries data, not decoration.** Every hue in the subject
   should mean something the legend or the caption explains. Frankel's
   advice: color is often overused, so add it only where it tells the
   reader something.

## 5. Text in the picture

1. **Readable at the size the picture is shown.** Check every label at
   the displayed size, not the rendered size: a 640-pixel golden shown
   400 pixels wide on a page shrinks its labels by a third. As a floor,
   label text is at least 11 pixels tall where it is displayed.
2. **Nothing overlaps.** Tick labels do not collide; titles do not sit
   on data; nothing is cut by a panel or the frame.
3. **Few words.** A caption under the picture does the explaining; text
   in the picture names things.

## 6. Show the technique working

1. **Catch a moment of use.** A picture of a technique shows it in use:
   the cursor, hand or brush at work, the selection made, and its effect
   visible in every view it reaches. A technique at rest looks like a
   screenshot of an empty program. App stores ask for the same thing:
   screenshots should show the app in use, not a title or a splash
   screen.
2. **Lead with the overview, then one idea per picture.** The first
   picture of a set shows what the technique is for, as a whole. Each
   one after it shows one feature, and says which in its caption.
3. **Pair, and match, what is compared.** Put the two things being
   compared side by side or overlaid, at the same scale and camera, with
   matching colors linking them (Frankel's pairing of a photograph with
   its graph).

## How to check a picture

Do this for every picture before it is committed, and again whenever the
scene, the camera or the window size changes.

1. **Name the subject** in one sentence.
2. **Look at it** at the size it will be shown, and as a thumbnail.
   Where does the eye land first? If it is not on the subject,
   recompose.
3. **Run the list:** subject largest and highest-contrast; nothing cut
   by the frame or a panel; margins even and small; three-quarter view,
   no accidental alignments; the same camera as the rest of its set;
   lit for shape; every label readable at display size; the technique
   shown in use.
4. **Look at the set together.** Put every picture of one program, or
   every picture on one page, side by side in a contact sheet, and check
   that they agree on camera, background and scale.
5. **For a showcase, offer choices.** Render two or three framings and
   let a person pick. A program that renders a picture can also check
   some of this list itself (how much of the frame the subject covers,
   whether a label lies outside the frame), but judging composition is
   still a person's job. An agent's own approval of its picture is not
   enough for a picture the public will see.

## Sources

- Palmer, S., Rosch, E., and Chase, P. (1981). Canonical perspective and
  the perception of objects. In *Attention and Performance IX*. The
  three-quarter "canonical view".
- Blanz, V., Tarr, M. J., and Bülthoff, H. H. (1999). [What object
  attributes determine canonical
  views?](https://kilthub.cmu.edu/articles/journal_contribution/What_object_attributes_determine_canonical_views_/6619112)
  *Perception* 28(5).
- Vázquez, P.-P., Feixas, M., Sbert, M., and Heidrich, W. (2001).
  [Viewpoint selection using viewpoint
  entropy](https://www.cs.ubc.ca/nest/imager/tr/2001/vazquez.2001a/vazquez.2001a.pdf).
  VMV 2001.
- Bordoloi, U. D., and Shen, H.-W. (2005). [View selection for volume
  rendering](https://web.cse.ohio-state.edu/~shen.94/Research/Gravity/Project_3_files/Bordoloi2005.pdf).
  IEEE Visualization 2005.
- Halle, M., and Meng, J. (2003). LightKit: a lighting system for
  effective visualization. IEEE Visualization 2003, 363-370; see VTK's
  [vtkLightKit](https://vtk.org/doc/nightly/html/classvtkLightKit.html).
- Munzner, T. (2014). *Visualization Analysis and Design*, chapter 6,
  "Rules of Thumb" (no unjustified 3D); see her [rules of thumb
  slides](https://www.cs.ubc.ca/~tmm/courses/436V-20/slides/rulesofthumb.pdf).
- Ware, C. *Information Visualization: Perception for Design*, the
  chapter on space perception (depth cues; Ware and Franck 1996 on
  motion and stereo).
- Frankel, F. C. (2018). *Picturing Science and Engineering*. MIT
  Press; see the [MIT News
  interview](https://news.mit.edu/2018/felice-frankel-picturing-science-engineering-1212)
  and the [Nature review](https://www.nature.com/articles/d41586-019-00349-w/).
- Rougier, N. P., Droettboom, M., and Bourne, P. E. (2014). [Ten simple
  rules for better figures](https://pmc.ncbi.nlm.nih.gov/articles/PMC4161295).
  *PLOS Computational Biology* 10(9): e1003833.
- Bang, M. (1991; 2016). *Picture This: How Pictures Work*, with a
  foreword by Rudolf Arnheim. Size, placement and pictorial weight.
- Bradley, S. (2015). [Design principles: dominance, focal points and
  hierarchy](https://www.smashingmagazine.com/2015/02/design-principles-dominance-focal-points-hierarchy/).
  Smashing Magazine.
- Apple. [App Review guideline 2.3.3,
  screenshots](https://developer.apple.com/help/app-review/guideline-reference/2-3-3-screenshots)
  (show the app in use).
