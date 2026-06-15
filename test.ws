wand spell multiply(wand a, wand b) {
    returnspell a * b;
}

wand hogwarts() {

    wand num1 = 5;
    wand num2 = 4;

    wand result;
    result = multiply(num1, num2);

    say "Result:";
    say result;

    ifmagic (result > 10) {
        say "Powerful spell!";
    }
    otherwise {
        say "Weak spell!";
    }

    returnspell 0;
}