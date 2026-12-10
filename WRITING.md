<!-- ivlab/lab-conventions DRAFT (not yet tagged). Copied verbatim into each
     lab repository by sync.py; edit it in ivlab/lab-conventions, never in a
     copy. -->

# Writing for the people who use our software

How the IV/LAB writes the guides, tutorials, READMEs and example
descriptions that people read to learn its software. The model is Dan
Keefe's own writing for programmers who are new to a library: MinGfx's
installation guide, the MinVR3 README, and the CSCI 5607 assignment
handouts. This page describes that style so that anyone, a person or an
AI agent, can write a page that sits comfortably next to those.

It covers pages for users. Comments and doc comments in code follow
CONVENTIONS.md, section 6; pictures follow [PICTURES.md](PICTURES.md).

**Status: a draft for Dan to correct.** Correct this page rather than
the pages written from it.

## Who you are writing to

A capable programmer who has not used this software before and may be
new to some of the tools around it (CMake, OpenGL, Unity, a headset).
Picture a new graduate student in the lab. They are smart, they are
busy, and they want to get something running and then make it their
own.

## The voice

1. **Talk to the reader as "you", and speak for the lab as "we".**
   "You will need to install CMake." "We recommend starting with the
   `Tool` class." "Let's do that now." The writer is a person who has
   done this before and is sitting next to the reader.

2. **Write full sentences that connect.** Use the ordinary words that
   carry a reader from one step to the next: "First", "Now", "Next",
   "So", "Then", "Finally", "Once you make this change...". Contractions
   are fine. A sentence may run long if it reads naturally aloud.

3. **Say what the reader should expect to see, and what to do when they
   don't.** After a command, describe the result: "This time the
   configure step will take a while, perhaps 5 minutes." Head off the
   scare before it happens: "Do not be alarmed when the whole options
   window turns red -- that is normal behavior." If something can go
   wrong at a step, say so there, and say what to do.

4. **Give the reason along with the instruction.** "With CMake, it's
   best to do an out-of-source build. That means..." A reader who knows
   why can adapt the step to their own machine.

5. **Offer background to those who need it, and label it so the rest
   can skip it.** "If you are new to CMake, this is the minimum
   background you should have." "If you're new to C++, think of these
   static member functions as similar to constructors."

6. **Make recommendations, and own them.** "It's possible to still use
   ccmake, but we do not recommend it." "This is good practice." When
   there are two ways, say which one we use and why.

7. **Be concrete.** Real folder names, real commands, real file names.
   "Libraries will get installed to a `lib/` directory. Include files
   will go in `include/`."

8. **Open with the big picture.** A page starts by saying what the
   reader is about to do and why it is worth doing, in a short
   paragraph, before the first step. The 5607 handouts all begin this
   way: what the topic is, then "In this assignment you will...".

9. **Emphasis is rare and plain.** An occasional "IMPORTANT:" or
   "Note:" at the start of a sentence that really is one. Bold is for
   the names of things being defined, not for decoration.

## The shape of a how-to page

- A short overview: what you will have at the end.
- Prereqs.
- Numbered steps, each with a heading that says what to do ("Create
  Your Own Project"). Within a step: a sentence of lead-in, the
  commands, then what happened and what to check.
- After the steps, where to go next.

A handout-style page (an assignment, a tutorial with an exercise)
follows the 5607 pattern: Introduction, What's given, What you write.

## Pictures

Software about graphics and visualization is taught with pictures. Put a
picture of the finished program near the top, so the reader knows where
they are headed, and one after each step that changes what is on the
screen, right after the sentence that says what they should see. The
pictures are drawn by the program the page builds, never mocked up, and
each has alt text that says what it shows. How to compose them is in
[PICTURES.md](PICTURES.md).

## What to leave out

These are the habits that make a page read as machine-written. Each has
an example from an earlier draft of the lab's own pages.

| habit | example | instead |
|---|---|---|
| Sentence fragments standing in for description | "A teapot on a lit floor." | "You should see a window with a teapot sitting on a lit floor." |
| A bold maxim opening each bullet | "**You never make a view or a projection matrix.**" | Explain it in a sentence or two of ordinary prose, at the point in the walk-through where it comes up. |
| The page describing itself | "This page takes you from nothing to a program of your own." | Say what the reader will do: "In this guide, you will build the library and then create your first program." |
| Compressed, telegraphic phrasing | "Any folder will do." "Escape closes it." | "You can use any folder you like for this." "Press Escape to quit." |
| Lists of three for rhythm | "what it shows, its controls, and its picture" when only two matter | List what there is. |
| Aphorisms and contrasts built for effect | "A setup is about a place; the data is about the machine." | Say the plain fact. |
| A summary sentence that restates the paragraph | "That one habit is what lets the same program..." | Stop when the explanation is done. |
| Abstract nouns for simple things | "the on-ramp", "the user path" | "getting started", "what a new user reads" |
| The project's history and decisions | "adopted 2026-09-27", "milestone M34b", "Dan's decision" | Leave it out. It belongs in the project's context document (CONVENTIONS.md, section 10). |
| Reasons for how we wrote the page | "kept short because..." | State what is true and what to do. |

The 5607 handouts' rule applies everywhere: a page for users states what
is true and what to do, never how we decided it. Example code that a
page shows teaches one thing.

## Still required

American spelling. Every class, function, flag and file name checked
against the source. Every command run before it is printed. Code in a
guide taken from a file that the build compiles.
