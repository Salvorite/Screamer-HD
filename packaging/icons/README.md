# Program icon

`screamer-hd.svg` is the program's icon: a sports car on a road at sunset, drawn for Screamer HD.
It uses none of the original game's art or logos (the Screamer name is a trademark of others).
The PNGs are made from it; after changing the SVG, make them again with:

```sh
for s in 16 22 24 32 48 64 128 256 512; do rsvg-convert -w $s -h $s screamer-hd.svg -o screamer-hd-$s.png; done
```

## Credit

The car is the `car-sport` icon of [Ionicons](https://ionic.io/ionicons) (`src/svg/car-sport.svg` in
<https://github.com/ionic-team/ionicons>), copyright (c) 2015-present Ionic, used under the MIT licence:
`LICENSE-ionicons.txt`, which must go with any package that includes the icon.
