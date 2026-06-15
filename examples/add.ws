wand spell add(wand a, wand b) {
    returnspell a + b;
}

wand hogwarts() {

    wand x = 10;
    wand y = 20;
    wand total;

    total = add(x, y);

    say "Total points:";
    say total;

    ifmagic (total > 20) {
        say "Great magic!";
    }
    otherwise {
        say "Keep practicing!";
    }

    returnspell 0;
}