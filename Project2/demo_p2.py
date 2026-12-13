"""Chạy ván seed 1 của Alpha-Beta + BFS qua vòng lặp chuẩn của CS188."""
import random
import sys
import pacman

if __name__ == '__main__':
    opts = ['-l', 'p2_me_cung_41_seed_23', '-p', 'MazeAlphaBetaAgent', '-a', 'depth=1',
            '-g', 'RandomGhost', '-k', '2', '-z', '0.65', '--frameTime', '0.04']
    if '--quiet' in sys.argv:
        opts.append('-q')
    args = pacman.readCommand(opts)
    random.seed(1)
    game = pacman.runGames(**args)[0]
    print('Pacman turns:', sum(i == 0 for i, _ in game.moveHistory))
