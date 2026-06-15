# Wizard Script Language Guide

Wizard Script is a small educational programming language that compiles to C++.

## Program Entry Point

Every program must contain a `hogwarts` main function:

```ws
wand hogwarts() {
    returnspell 0;
}
```

## Functions

```ws
wand spell add(wand a, wand b) {
    returnspell a + b;
}
```

## Variables

```ws
wand age = 21;
potion score = 95.5;
magicword name = "Harry";
charm isReady = lumos;
```

## Input and Output

```ws
magicword name;
say "Enter your name:";
hear name;
say name;
```

## Conditions

```ws
ifmagic (score > 50) {
    say "Passed";
}
otherwise {
    say "Try again";
}
```

## Loops

```ws
repeat (wand i = 0; i < 5; i = i + 1) {
    say i;
}

whilemagic (i < 10) {
    i = i + 1;
}
```

## Operators

- Arithmetic: `+`, `-`, `*`, `/`, `%`
- Comparison: `==`, `!=`, `<`, `>`, `<=`, `>=`
- Logical: `&&`, `||`, `!`

## Type Rules

- Arithmetic operations are valid between matching numeric types.
- `wand` and `potion` arithmetic produces `potion`.
- Conditions in `ifmagic`, `whilemagic`, and `repeat` must be `charm`.
- Function return values must match the declared return type.
