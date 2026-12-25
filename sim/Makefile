# Host simulator build.  Musashi (68000 core) is not shipped:
# place its sources in musashi/ next to this Makefile first
# (see docs/reproduction/musashi-sim.md).  Objects go to obj/.
CC      = gcc
CFLAGS  = -O2 -Wall -Wextra -I musashi
OBJ     = obj/m68kcpu.o obj/m68kdasm.o obj/m68kops.o obj/softfloat.o

emu: emu.c $(OBJ)
	$(CC) $(CFLAGS) -o $@ emu.c $(OBJ) -lm

obj/%.o: musashi/%.c musashi/m68kops.h
	@mkdir -p obj
	$(CC) $(CFLAGS) -c $< -o $@

obj/softfloat.o: musashi/softfloat/softfloat.c
	@mkdir -p obj
	$(CC) $(CFLAGS) -c $< -o $@

musashi/m68kops.c musashi/m68kops.h: musashi/m68kmake
	cd musashi && ./m68kmake

musashi/m68kmake: musashi/m68kmake.c
	$(CC) -O2 -o $@ $<

clean:
	rm -rf obj emu
