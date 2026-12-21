# coding=utf-8

"""
TreeNode类及其各种方法实现，尝试完成了以下几点：

1.原有代码改进
    ① __init__先建好parent、children再挂父节点。
    ② add_child增加成环检查，防止自己或者自己的祖先被挂成孩子。
    ③ add_child时node自动和旧父节点断联，防止一个节点同时出现在两个父节点的children列表。
    ④ add_child重复挂同一个子节点时，不会产生重复项，该子节点移到children末尾。

2.基础函数和新增功能
    ① 补全add_children/remove/move/find/get_siblings/get_descendants/get_tier基本功能,
      其中get_descendants支持先序/中序/后序/广度优先这四种遍历顺序，且支持大小写中英文变化。
    ② 新增get_ancestors(): 返回从父节点到根节点的祖先列表，不含自己，由近到远。
    ③ 新增get_path(): 返回从根到自己的路径节点列表，含根和自己，由远到近。
    ④ 新增find_all(k,v): 按 data[k]== v 筛选节点 
    ⑤ 新增inorder_subtree(): 多叉树中序遍历的子树展开，供get_descendants的中序遍历使用

3.测试实例
    ① 菜鸟驿站货架管理（驿站→货架→层→包裹，name即取件码）
        建架 → 新包裹入库(add_children) → 盘点货架与四种遍历顺序(get_descendants + 中文/大小写别名)
        → 按取件码查件(find) → 同层/同架关系(get_siblings) → 层级定位(get_tier) → 滞留件转货架(move)
        → 取件引导(get_path) → 取件出库(remove)

        边界检测：把货架挂到自己的层下面，被拒(防成环) / 重复扫码入库不产生重复项 /
                 驿站根节点 remove 无事发生 / 传入节点非 TreeNode 被拒

    ② 家庭WiFi设备拓扑（家庭网络→光猫→路由器/AP→终端设备）
        建网络设备拓扑 → 查设备并读IP(find) → 同AP设备与AP间兄弟(get_siblings)
        → 按层统计全屋设备(bfs + get_tier) → 客厅新增设备(add_children)
        → 断网排查离线设备(find_all) → 笔记本换房间使用(move) → 旧手机下线(remove)
        → 路由器换新(remove整棵子树 + 新路由上线 + 设备move重新接入)

"""

class TreeNode:
    def __init__(self, name='root', data=None, parent=None, children=None):
        self.name = name
        self.data = data

        # 先初始化parent和children，保证后面调用add_child时这些属性一定已存在
        self.parent = None
        self.children = []
        
        if parent:
            assert isinstance(parent, TreeNode)
            parent.add_child(self)
        
        if children:
            for child in children:
                self.add_child(child)

    def add_child(self, node):
        """
        改进：
        1.做了成环检测。node是自己的祖先时不会把node挂上去，防止成环。
        2.node原本有父节点时先和旧父节点断联，从父节点的子节点列表中删除，避免node同时出现在两个父节点的children列表。
        3.node已经是自己的子节点时先删掉再添加，位置移到末尾，防止出现重复项。
        """
        assert isinstance(node, TreeNode)

        # 从当前节点向上找祖先
        # 如果要挂的node是自己或自己的祖先，挂上去会形成环，防止这种情况出现
        current = self
        while current:
            assert current is not node
            current = current.parent

        # 如果node本身有父节点，先把node从旧父节点的子节点中删掉
        # 避免同一个节点在两个父节点的children列表里同时出现
        # 如果node本身是自己的子节点，也会先删掉再添加
        if node.parent:
            node.parent.children.remove(node)

        # 建立新的父子关系
        node.parent = self
        self.children.append(node)

    def add_children(self, nodes):
        """
        一次性给当前节点添加多个子节点。
        其中add_child会自动完成类型检查、旧父节点断联和成环检查。
        """
        for node in nodes:
            self.add_child(node)

    def remove(self):
        """
        把当前节点和其子树从父节点移除。
        根节点没有父节点，所以对根节点调用remove()无事发生。
        """
        # 存在父节点时才能从父节点的children列表删掉自己
        if self.parent:
            self.parent.children.remove(self)
            self.parent = None

    def move(self, new_parent):
        """
        把当前节点和其子树移动到新父节点下边。
        其中旧父节点断联、防止成环等操作都在add_child中完成。
        """
        assert isinstance(new_parent, TreeNode)
        new_parent.add_child(self)

    def find(self, name):
        """
        在当前节点和其子树中查找第一个名字为name的节点。
        全都找不到就返回None。
        """
        # 先检查自己，再递归检查每个孩子的子树
        if self.name == name:
            return self
        for child in self.children:
            node = child.find(name)
            # child.find()找不到会返回None，如果node不是None才返回node
            if node is not None:
                return node
        return None
    
    def get_siblings(self):
        """
        返回当前节点的所有兄弟节点。
        """
        # 不是根节点的话，就返回父节点的children中除自己以外的节点
        if self.parent:
            return [node for node in self.parent.children if node is not self]
        # 根节点就返回空列表
        return []
    
    def get_descendants(self, mode='preorder'):
        """
        返回当前节点的所有后代节点。
        遍历方式可以选广度优先(bfs)、深度优先先序(preorder/dfs，dfs默认先序)、
        深度优先中序(inorder)、深度优先后序(postorder)
        """
        assert isinstance(mode, str)
        mode = mode.strip().lower()

        if mode in ('preorder','pre','dfs','depth','深度','深度优先','先序'):
            xs = []
            for child in self.children:
                xs.append(child)
                xs.extend(child.get_descendants('preorder'))
            return xs

        if mode in ('postorder','post','后序'):
            xs = []
            for child in self.children:
                xs.extend(child.get_descendants('postorder'))
                xs.append(child)
            return xs

        if mode in ('inorder','in','中序'):
            xs = []
            for child in self.children:
                xs.extend(child.inorder_subtree())
            return xs

        if mode in ('bfs','breadth','level','广度','广度优先','层序'):
            xs = []
            # 用list模拟对列，取出队首节点，再把它的孩子放到队尾
            queue = list(self.children)
            while queue:
                node = queue.pop(0)
                xs.append(node)
                queue.extend(node.children)
            return xs

        # 传入不认识的mode时报错，避免这里偷偷返回错误结果
        raise ValueError(f'unknown mode: {mode!r}')
    
    def inorder_subtree(self):
        """
        返回以当前节点为根的子树的中序节点列表，包含当前节点。
        对多叉树就是先遍历第一个孩子的子树，再访问当前节点，然后依次遍历其余孩子的子树。
        """
        xs = []
        if self.children:
            xs.extend(self.children[0].inorder_subtree())
            xs.append(self)
            for child in self.children[1:]:
                xs.extend(child.inorder_subtree())
        else:
            xs.append(self)
        return xs
    
    def get_tier(self):
        """
        返回当前节点到根节点的距离，即它所在的层级。
        根节点层级为0，它的子节点层级为1，以此类推。
        """
        tier = 0
        node = self.parent
        while node:
            tier += 1
            node = node.parent
        return tier

    def get_ancestors(self):
        """
        返回从父节点到根节点的祖先列表，不含自己，由近到远。
        """
        xs = []
        node = self.parent
        while node is not None:
            xs.append(node)
            node = node.parent
        return xs
    
    def get_path(self):
        """
        返回从根到自己的路径节点列表，含根和自己，由远到近。
        """
        return list(reversed(self.get_ancestors())) + [self]

    def find_all(self, key, value):
        """
        返回当前节点及子树中data[key]=value的所有节点，按先序给出。
        没有该字段的节点自动跳过，不会报错。
        """
        xs = [self] if (self.data or {}).get(key) == value else []
        for child in self.children:
            xs.extend(child.find_all(key, value))
        return xs
    
    def _to_strings(self, xs, _prefix='', _last=True):
        """
        Generate a line string from the node, add it to list *xs*, 
        then recursively operate all children of the node.

        Parameters
        ----------
        xs : list
            A list of strings containing lines of the tree representation
        _prefix : str
            Prefix string of the node line, only used by self recursion
        _last : bool
            Boolean for whether the node is the last child, only used by self recursion
        """        
        xs.append(''.join([_prefix, '└── ' if _last else '├── ', self.name]))
        _prefix += '    ' if _last else '│   '
        count = len(self.children)
        for n, node in enumerate(self.children):
            _last = n == (count - 1)
            node._to_strings(xs, _prefix, _last)

    def __str__(self):
        return self.name

    def __repr__(self):
        xs = [self.name]
        if self.children:
            for node in self.children[:-1]:
                node._to_strings(xs, _last=False)
            self.children[-1]._to_strings(xs, _last=True)
        return '\n'.join(xs)


if __name__ == '__main__':

    def show_find(root, name):
        """
        按名字查找并打印结果，返回节点，找不到返回None。
        """
        node = root.find(name)
        if node is None:
            print(f'find {name} -> 未找到')
        else:
            print(f'find {name} -> {node.data}')
        return node

    def node_names(nodes):
        """
        把节点列表转换成名字列表，方便打印和断言。
        """
        return [node.name for node in nodes]


    """
    测试数据集一：菜鸟驿站货架管理
    现实含义：菜鸟驿站按照“驿站->货架->层->包裹”的结构来管理快递。
    可以看作一个树结构：

    菜鸟驿站（华师大普陀店）
      ├── 6号货架
      │   ├── 6-1层
      │   │   ├── 6-1-001
      │   │   └── 6-1-002
      │   └── 6-2层
      │       └── 6-2-001
      └── 7号货架
          ├── 7-1层
          │   └── 7-1-001
          └── 7-2层
              └── 7-2-001
    包裹节点的name就是取件码，data保存收件人、手机尾号和包裹状态。

    """
    # 根节点为一个驿站，子节点为两个货架
    station = TreeNode(
        name='菜鸟驿站（华师大普陀店）',
        data={'位置': '枣阳路460号门河西食堂后门', '营业时间': '周一至周日08:30-19:00'})
    shelf_6 = TreeNode(name='6号货架', data={'类型': '普通件'}, parent=station)
    shelf_7 = TreeNode(name='7号货架', data={'类型': '大件/滞留件'}, parent=station)

    # 货架子节点为层
    shelf_6_layer1 = TreeNode(
        name='6-1层', data={'层高': '1.2m', '承重': '30kg'}, parent=shelf_6)
    shelf_6_layer2 = TreeNode(
        name='6-2层', data={'层高': '1.2m', '承重': '30kg'}, parent=shelf_6)
    shelf_7_layer1 = TreeNode(
        name='7-1层', data={'层高': '1.5m', '承重': '50kg'}, parent=shelf_7)
    shelf_7_layer2 = TreeNode(
        name='7-2层', data={'层高': '1.5m', '承重': '50kg'}, parent=shelf_7)

    # 再下一层为放在各个地方的五个包裹
    p1 = TreeNode(
        name='6-1-001',
        data={'收件人': '张三', '手机尾号': '1234', '状态': '待取'},
        parent=shelf_6_layer1)
    p2 = TreeNode(
        name='6-1-002',
        data={'收件人': '李四', '手机尾号': '5678', '状态': '待取'},
        parent=shelf_6_layer1)
    p3 = TreeNode(
        name='6-2-001',
        data={'收件人': '王五', '手机尾号': '4321', '状态': '已通知'},
        parent=shelf_6_layer2)
    p4 = TreeNode(
        name='7-1-001',
        data={'收件人': '赵六', '手机尾号': '8765', '状态': '待取'},
        parent=shelf_7_layer1)
    p5 = TreeNode(
        name='7-2-001',
        data={'收件人': '孙七', '手机尾号': '2468', '状态': '待取'},
        parent=shelf_7_layer2)

    print('-' * 30)
    print('测试数据集一：菜鸟驿站货架管理')
    print('-' * 30)
    print('初始货架：')
    print(repr(station))

    # 测试__str__: 打印节点时只输出节点名字
    assert str(p1) == '6-1-001'
    assert str(station) == '菜鸟驿站（华师大普陀店）'

    # 测试add_children: 模拟新到两件包裹，一起放进 6-1层
    print('\n测试add_children: 新到两件包裹，一起放进 6-1层')
    new_p1 = TreeNode(
        name='6-1-003',
        data={'收件人': '周八', '手机尾号': '1357', '状态': '刚入库'})
    new_p2 = TreeNode(
        name='6-1-004',
        data={'收件人': '吴九', '手机尾号': '2469', '状态': '刚入库'})
    shelf_6_layer1.add_children([new_p1, new_p2])
    assert new_p1.parent is shelf_6_layer1
    assert new_p2.parent is shelf_6_layer1
    assert station.find('6-1-003') is new_p1
    assert station.find('6-1-004') is new_p2
    print('新包裹 6-1-003、6-1-004 已放入 6-1层')
    print('\n现在货架：')
    print(repr(station))

    # 测试get_descendants: 列出加完包裹后某个货架下的全部节点
    print('\n测试get_descendants: 加完包裹后某个货架下的全部节点')
    assert node_names(shelf_6.get_descendants()) == [
        '6-1层', '6-1-001', '6-1-002', '6-1-003', '6-1-004',
        '6-2层', '6-2-001']
    assert len(shelf_7.get_descendants()) == 4
    print('6号货架的全部后代 ->', node_names(shelf_6.get_descendants()))

    # 测试find: 按取件码查包裹，查不到时返回None
    print('\n测试find: 按取件码查包裹，查不到时返回None')
    found = show_find(station, '6-1-002')
    assert found is p2
    assert found.data['收件人'] == '李四'
    assert show_find(station, '9-9-999') is None

    # 测试get_siblings: 同层包裹、同货架其他层，同时根节点没有兄弟
    print('\n测试get_siblings: 同层包裹、同货架其他层')
    assert node_names(p1.get_siblings()) == ['6-1-002', '6-1-003', '6-1-004']
    assert node_names(shelf_6_layer1.get_siblings()) == ['6-2层']
    assert station.get_siblings() == []
    print('6-1-001 的同层包裹 ->', node_names(p1.get_siblings()))
    print('6-1层 的同货架其他层 ->', node_names(shelf_6_layer1.get_siblings()))

    # 测试get_tier: 根为0，货架1，层2，包裹3
    print('\n测试get_tier:')
    assert station.get_tier() == 0
    assert shelf_6.get_tier() == 1
    assert shelf_6_layer1.get_tier() == 2
    assert p1.get_tier() == 3
    print(f'层级：驿站={station.get_tier()}, 6号货架={shelf_6.get_tier()}, 6-1层={shelf_6_layer1.get_tier()}, 包裹={p1.get_tier()}')

    # 测试get_descendants: 四种遍历顺序，先序、中序、后序、广度
    print('\n测试get_descendants(四种遍历顺序):')
    preorder = node_names(station.get_descendants('preorder'))
    inorder = node_names(station.get_descendants('inorder'))
    postorder = node_names(station.get_descendants('postorder'))
    bfs_order = node_names(station.get_descendants('bfs'))
    assert preorder == [
        '6号货架', '6-1层', '6-1-001', '6-1-002', '6-1-003', '6-1-004',
        '6-2层', '6-2-001',
        '7号货架', '7-1层', '7-1-001', '7-2层', '7-2-001']
    assert inorder == [
        '6-1-001', '6-1层', '6-1-002', '6-1-003', '6-1-004',
        '6号货架', '6-2-001', '6-2层',
        '7-1-001', '7-1层', '7号货架', '7-2-001', '7-2层']
    assert postorder == [
        '6-1-001', '6-1-002', '6-1-003', '6-1-004', '6-1层',
        '6-2-001', '6-2层', '6号货架',
        '7-1-001', '7-1层', '7-2-001', '7-2层', '7号货架']
    assert bfs_order == [
        '6号货架', '7号货架', '6-1层', '6-2层', '7-1层', '7-2层',
        '6-1-001', '6-1-002', '6-1-003', '6-1-004',
        '6-2-001', '7-1-001', '7-2-001']
    print('先序 ->', preorder)
    print('中序 ->', inorder)
    print('后序 ->', postorder)
    print('广度 ->', bfs_order)

    # 测试get_descendants: 中文和大小写别名，如先序、BFS、广度优先
    print('\n测试get_descendants(中文和大小写别名):')
    assert node_names(station.get_descendants('先序')) == preorder
    assert node_names(station.get_descendants('BFS')) == bfs_order
    assert node_names(station.get_descendants('广度优先')) == bfs_order
    print('中文/大小写遍历别名 -> 测试成功')

    # 测试move: 王五的滞留件从6号货架第2层转到7号货架第2层
    print('\n测试move: 王五的滞留件从6号货架第2层转到7号货架第2层')
    p3.move(shelf_7_layer2)
    assert p3.parent is shelf_7_layer2
    assert p3 in shelf_7_layer2.children
    assert p3 not in shelf_6_layer2.children
    assert shelf_6_layer2.get_descendants() == []
    print('6-2-001 已从 6-2层 转到 7-2层')

    # 测试get_path: 取件引导,告诉用户去哪个货架哪一层取件
    print('\n测试get_path: 李四来取件，为ta生成取件引导')
    guide = ' → '.join(node_names(p2.get_path()))
    assert guide == '菜鸟驿站（华师大普陀店） → 6号货架 → 6-1层 → 6-1-002'
    print('取件引导 ->', guide)

    # 测试remove: 李四取件后，把包裹记录从树中移除
    print('\n测试remove: 李四取件后，把包裹记录从树中移除')
    p2.remove()
    assert p2.parent is None
    assert p2 not in shelf_6_layer1.children
    assert station.find('6-1-002') is None
    print('6-1-002 已取件出库')

    print('\n现在货架：')
    print(repr(station))

    # 边界检测
    # 误操作：把 6号货架 挂到它自己的层下面 —— 会成环
    try:
        shelf_6.move(shelf_6_layer1)
    except AssertionError:
        print('\n[边界检测] 尝试把货架移到自己的层下边 -> 会成环，已拒绝操作')
    assert shelf_6.parent is station

    # 重复扫码入库：入库时，同一个取件码再扫一次，不能出现两条记录
    shelf_6_layer1.add_child(p1)
    assert shelf_6_layer1.children.count(p1) == 1
    assert node_names(shelf_6_layer1.children) == ['6-1-003', '6-1-004', '6-1-001']
    print('[边界检测] 6-1-001重复扫码入库 -> 无重复项，6-1-001移到末尾')
    
    # 驿站是根节点，不能被删除
    station.remove()
    assert station.parent is None and shelf_6.parent is station
    print('[边界检测] 删除包裹信息时不小心点到了删除驿站 -> 无事发生')

    # 把字符串当节点传进来，应被拒绝
    try:
        shelf_6.add_child('6-9-999')
    except AssertionError:
        print('[边界检测] 传入的上架包裹不是TreeNode类型 -> 已拒绝操作\n')
    
    
    """
    测试数据集二：家庭WiFi设备拓扑
    现实含义：家庭网络的连接关系可以看成一个树结构：

    家庭网络
    └── 光猫
        ├── 客厅路由器
        │   ├── 客厅电视
        │   └── 扫地机器人
        ├── 卧室AP
        │   ├── 我的笔记本
        │   ├── 平板
        │   └── 旧手机
        └── 书房AP
            ├── 台式机
            └── 打印机
    设备的data保存IP地址和在线状态，便于模拟设备在哪个AP下

    """
    home = TreeNode(
        name='家庭网络',
        data={'宽带': '电信300M', '光猫位置': '客厅弱电箱'})
    modem = TreeNode(
        name='光猫',
        data={'型号': 'HG8145V5', '在线': True},
        parent=home)
    
    living_router = TreeNode(
        name='客厅路由器',
        data={'SSID': 'Home-2.4G', 'IP': '192.168.1.1'},
        parent=modem)
    bedroom_ap = TreeNode(
        name='卧室AP',
        data={'SSID': 'Home-5G-Bedroom', 'IP': '192.168.1.2'},
        parent=modem)
    study_ap = TreeNode(
        name='书房AP',
        data={'SSID': 'Home-5G-Study', 'IP': '192.168.1.3'},
        parent=modem)

    tv = TreeNode(
        name='客厅电视',
        data={'IP': '192.168.1.101', '在线': True},
        parent=living_router)
    robot = TreeNode(
        name='扫地机器人',
        data={'IP': '192.168.1.102', '在线': True},
        parent=living_router)
    laptop = TreeNode(
        name='我的笔记本',
        data={'IP': '192.168.1.201', '在线': True},
        parent=bedroom_ap)
    tablet = TreeNode(
        name='平板',
        data={'IP': '192.168.1.202', '在线': True},
        parent=bedroom_ap)
    old_phone = TreeNode(
        name='旧手机',
        data={'IP': '192.168.1.203', '在线': False},
        parent=bedroom_ap)
    desktop = TreeNode(
        name='台式机',
        data={'IP': '192.168.1.301', '在线': True},
        parent=study_ap)
    printer = TreeNode(
        name='打印机',
        data={'IP': '192.168.1.302', '在线': False},
        parent=study_ap)


    print('-' * 30)
    print('测试数据集二：家庭WiFi设备拓扑')
    print('-' * 30)
    print('初始网络：')
    print(repr(home))

    # 测试__str__: 打印设备节点时只输出设备名
    assert str(laptop) == '我的笔记本'

    # 测试find: 按设备名查它在哪个节点下，查不到时返回None
    print('\n测试find: 按设备名查它在哪个节点下')
    found_device = show_find(home, '我的笔记本')
    assert found_device is laptop
    assert found_device.data['IP'] == '192.168.1.201'
    assert show_find(home, '不存在的设备') is None

    # 测试get_siblings: 同一个AP/路由器下的其他设备
    print('\n测试get_siblings: 同一个AP/路由器下的其他设备')
    assert node_names(laptop.get_siblings()) == ['平板', '旧手机']
    assert node_names(tv.get_siblings()) == ['扫地机器人']
    assert node_names(living_router.get_siblings()) == ['卧室AP', '书房AP']
    assert home.get_siblings() == []
    print('我的笔记本的同AP设备 ->', node_names(laptop.get_siblings()))

    # 测试get_descendants(bfs)+get_tier: 按层看全屋设备，用广度优先+get_tier分组
    print('\n测试get_descendants(bfs)+get_tier: 按层统计网络，看全屋设备')
    by_tier = {}
    for node in [home] + home.get_descendants('bfs'):
        by_tier.setdefault(node.get_tier(), []).append(node.name)
    assert by_tier[2] == ['客厅路由器', '卧室AP', '书房AP']
    for tier, names in sorted(by_tier.items()):
        print(f'  第{tier}层 -> {names}')

    # 测试add_children: 客厅新增两个智能设备
    print('\n测试add_children: 客厅新增两个智能设备')
    speaker = TreeNode(
        name='智能音箱', 
        data={'IP': '192.168.1.103', '在线': True})
    camera = TreeNode(
        name='摄像头', 
        data={'IP': '192.168.1.303', '在线': True})
    living_router.add_children([speaker, camera])
    assert speaker.parent is living_router
    assert camera.parent is living_router
    assert home.find('智能音箱') is speaker
    assert home.find('摄像头') is camera
    print('客厅新增 智能音箱、摄像头')

    # 测试find_all: 断网排查，列出离线设备
    print('\n测试find_all: 断网排查，列出离线设备')
    offline = home.find_all('在线', False)
    assert node_names(offline) == ['旧手机', '打印机']
    print('离线设备 ->', node_names(offline))

    # 测试move: 笔记本换房间使用，从卧室AP改连到客厅路由器
    print('\n测试move: 笔记本从卧室拿到客厅，换房间使用，从卧室AP改连到客厅路由器')
    laptop.move(living_router)
    assert laptop.parent is living_router
    assert laptop not in bedroom_ap.children
    assert laptop in living_router.children
    assert node_names(laptop.get_siblings()) == ['客厅电视', '扫地机器人', '智能音箱', '摄像头']
    assert laptop.get_tier() == 3
    print('我的笔记本 已从 卧室AP 改连到 客厅路由器')

    # 测试remove: 旧手机淘汰了，从网络拓扑中下线
    print('\n测试remove: 旧手机淘汰了，从网络拓扑中下线')
    old_phone.remove()
    assert old_phone.parent is None
    assert old_phone not in bedroom_ap.children
    assert home.find('旧手机') is None
    assert node_names(bedroom_ap.get_descendants()) == ['平板']
    assert len(home.get_descendants()) == 12
    print('旧手机 已下线并从网络拓扑中移除')

    print('\n修改后的网络：')
    print(repr(home))

    # 测试remove(整棵子树): 客厅路由器换新，整棵子树一起从拓扑里摘掉
    print('\n测试remove(整棵子树): 客厅路由器换新，其下设备一起掉线')
    before = len(home.get_descendants())
    assert before == 12

    victims = node_names(living_router.get_descendants())
    assert victims == ['客厅电视', '扫地机器人', '智能音箱', '摄像头', '我的笔记本']

    living_router.remove()
    assert living_router.parent is None
    # 未单独remove过的设备也查不到了
    assert home.find('客厅电视') is None
    assert home.find('我的笔记本') is None
    # 其他支路不受影响
    assert home.find('平板') is tablet
    assert home.find('台式机') is desktop
    assert len(home.get_descendants()) == 6

    print('客厅路由器换新，一起掉线的设备 ->', victims)
    print('后代数:', before, '->', len(home.get_descendants()))

    # 新路由器上线，挂在光猫下
    print('\n测试add_children+move: 新路由器上线，原设备重新接入')
    new_router = TreeNode(
        name='客厅路由器（新）',
        data={'型号': 'AX3000', 'SSID': 'Home-New', 'IP': '192.168.1.1'},
        parent=modem)
    assert new_router.parent is modem
    assert len(home.get_descendants()) == 7

    # 5台设备重新接入新路由，每台 move 一次，旧父列表会被清空
    for device in (tv, robot, speaker, camera, laptop):
        device.move(new_router)

    assert node_names(new_router.children) == [
        '客厅电视', '扫地机器人', '智能音箱', '摄像头', '我的笔记本']
    assert living_router.children == []
    assert home.find('客厅电视') is tv
    assert home.find('我的笔记本') is laptop
    assert laptop.get_tier() == 3
    assert len(home.get_descendants()) == 12
    print('设备重新接入后，后代数 ->', len(home.get_descendants()))
    print('新路由下的设备 ->', node_names(new_router.children))

    print('\n客厅路由器换新后的网络：')
    print(repr(home))


    # 结束哩
    print()
    print('-' * 23)
    print('两个测试集全部测试结束')
    print('-' * 23)
