from mini_piagent.tools.base import ToolSpec    



class ToolRegistry:
    def __init__(self):
        self.tools ={}
    def register(self,spec):
        if spec.name in self.tools:
            raise ValueError("something wrong 工具重复注册")
        else:
            self.tools[spec.name] = spec
    def get(self,name):
        return self.tools.get(name)
    def list_tools(self):
        return list(self.tools.keys())
    def export_specs(self):
        result = []
        for spec in self.tools.values():
            result.append(spec.to_schema())
        return result

