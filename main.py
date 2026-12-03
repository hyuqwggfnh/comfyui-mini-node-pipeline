from dataclasses import dataclass, field
from typing import Callable, Any

@dataclass
class Node:
    name: str
    fn: Callable[..., Any]
    inputs: list[str] = field(default_factory=list)

class Pipeline:
    def __init__(self):
        self.nodes = {}

    def add(self, node):
        self.nodes[node.name] = node
        return self

    def _topo(self):
        visited, order = set(), []
        def visit(name):
            if name in visited:
                return
            visited.add(name)
            for dep in self.nodes[name].inputs:
                visit(dep)
            order.append(name)
        for name in self.nodes:
            visit(name)
        return order

    def run(self, outputs):
        ctx = {}
        for name in self._topo():
            node = self.nodes[name]
            args = [ctx[i] for i in node.inputs]
            ctx[name] = node.fn(*args)
            print(name, '->', ctx[name])
        return {k: ctx[k] for k in outputs}

def load_prompt(text):
    return {'prompt': text, 'seed': 42}

def txt2img(prompt):
    return 'mock:' + prompt['prompt'] + ':' + str(prompt['seed'])

def upscale(image):
    return image.replace('mock', 'hires') + ':2x'

def save(image):
    return 'saved ' + image + ' to output.png'

if __name__ == '__main__':
    p = Pipeline()
    p.add(Node('prompt', load_prompt, []))
    p.add(Node('sampler', txt2img, ['prompt']))
    p.add(Node('upscale', upscale, ['sampler']))
    p.add(Node('save', save, ['upscale']))
    print('result:', p.run(['save']))