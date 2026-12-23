The tables behind count_the_points.html, cut at 100,000: one line "p a_p" for each prime p.
Written by tools/count_the_points_data.py from the full tables (every prime up to 1,000,000), which are not in the repository.
Rebuild a full table with tools/count_points.c, for example:
  cc -O2 -o count_points tools/count_points.c && ./count_points 0 -1 1 -10 -20 1000000 > FOLDER/ap-11a1.txt

curve, coefficients a1 a2 a3 a4 a6, SHA-256 of its full table
11a1  0 -1 1 -10 -20  958f775a3c64d6ea72237135136ed139b8535f7721f5bf999bc28a672e4c051d
37a1  0 0 1 -1 0  d7b024369b7b1151df5f1c534a6fabc95fc972ca0946a59e9983d06282b5d6bb
389a1  0 1 1 -2 0  f9bcc01b288cd08dd4ef7aa633523be7c5799e03ae3e89eab938d8f679a9c6d0
5077a1  0 0 1 -7 6  79037cd7c025ae777ee3dba81ecd41fb353012b0573c464ea0b959deb7428d9f
234446a1  1 -1 0 -79 289  9beaaacd09a58daf6ab6595197078d6c037ef015606be0b7c600054b4ad7743f
