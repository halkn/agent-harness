// 実行中の Bun が、package.json の packageManager の版と同じかを調べる。Bun 自身は食い違っても動く。
import { packageManager } from '../package.json';

const running = `bun@${Bun.version}`;
if (running !== packageManager) {
  console.error(`Bun の版が違う: 実行中は ${running}、package.json は ${packageManager}`);
  process.exit(1);
}
