# sample.tnt - demo TNT with filesystem, class, loop, import, etc

tnt age = 12
tnt name = "saeed"

tntprint("Hello", name, age)

# loop
tnt_for i in range(2):
    tntprint("i =", i)

# while
saeed_while age > 10:
    tntprint("decreasing age:", age)
    age = age - 1

# if/else
tnt_if age == 10:
    tntprint("age is 10")
tnt_else:
    tntprint("age is not 10")

# try/catch
tnt_try:
    x = 1/0
tnt_chatch as err:
    tntprint("Caught error:", err)

# class
saeed_class Person():
    tntFunc this_init(self, n):
        self.name = n
    tntFunc greet(self):
        tntprint("hi, I'm", self.name)

p = Person("Ali")
p.greet()

# filesystem demo
tnt_mkdir("demo_dir/subdir", parents=True)
tnt_touch("demo_dir/subdir/file1.txt")
tnt_ls("demo_dir")
tnt_cp("demo_dir/subdir/file1.txt", "demo_dir/subdir/file1_copy.txt")
tnt_mv("demo_dir/subdir/file1_copy.txt", "demo_dir/subdir/renamed.txt")
tnt_rm("demo_dir", recursive=True)
