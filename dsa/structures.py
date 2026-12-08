"""Custom linked-node data structures used by JobFlow's scheduler."""
class Node:
    def __init__(self, value): self.value, self.next = value, None

class JobLinkedList:
    def __init__(self): self.head=None; self._size=0
    def insert(self, job):
        n=Node(job)
        if not self.head: self.head=n
        else:
            cur=self.head
            while cur.next: cur=cur.next
            cur.next=n
        self._size+=1
    def search(self, job_id):
        cur=self.head
        while cur:
            if cur.value['id']==job_id: return cur.value
            cur=cur.next
        return None
    def delete(self, job_id):
        prev=None; cur=self.head
        while cur:
            if cur.value['id']==job_id:
                if prev: prev.next=cur.next
                else: self.head=cur.next
                self._size-=1; return cur.value
            prev,cur=cur,cur.next
        return None
    def traverse(self):
        out=[]; cur=self.head
        while cur: out.append(cur.value); cur=cur.next
        return out
    def get_size(self): return self._size

class LinkedQueue:
    def __init__(self): self.front=self.rear=None; self._size=0
    def enqueue(self, value):
        n=Node(value)
        if self.rear: self.rear.next=n
        else: self.front=n
        self.rear=n; self._size+=1
    def dequeue(self):
        if not self.front: return None
        value=self.front.value; self.front=self.front.next; self._size-=1
        if not self.front: self.rear=None
        return value
    def peek(self): return self.front.value if self.front else None
    def get_size(self): return self._size
    def is_empty(self): return self._size==0
    def contents(self):
        out=[]; cur=self.front
        while cur: out.append(cur.value); cur=cur.next
        return out

class LinkedPriorityQueue:
    RANK={'High':1,'Medium':2,'Low':3}
    def __init__(self): self.front=None; self._size=0
    def enqueue(self, value):
        n=Node(value); rank=self.RANK.get(value.get('priority','Low'),3)
        if not self.front or rank < self.RANK.get(self.front.value.get('priority','Low'),3): n.next=self.front; self.front=n
        else:
            cur=self.front
            while cur.next and self.RANK.get(cur.next.value.get('priority','Low'),3) <= rank: cur=cur.next
            n.next=cur.next; cur.next=n
        self._size+=1
    def dequeue(self):
        if not self.front: return None
        v=self.front.value; self.front=self.front.next; self._size-=1; return v
    def peek(self): return self.front.value if self.front else None
    def get_size(self): return self._size
    def is_empty(self): return self._size==0
    def contents(self):
        out=[]; cur=self.front
        while cur: out.append(cur.value); cur=cur.next
        return out

class LinkedStack:
    def __init__(self): self.top=None; self._size=0
    def push(self, value): n=Node(value); n.next=self.top; self.top=n; self._size+=1
    def pop(self):
        if not self.top: return None
        v=self.top.value; self.top=self.top.next; self._size-=1; return v
    def peek(self): return self.top.value if self.top else None
    def get_size(self): return self._size
    def is_empty(self): return self._size==0
    def contents(self):
        out=[]; cur=self.top
        while cur: out.append(cur.value); cur=cur.next
        return out

def linear_search(items, query, fields=('id','title','team')):
    q=str(query).casefold()
    return [x for x in items if any(q in str(x.get(f,'' )).casefold() for f in fields)]

def merge_sort(items, key):
    if len(items)<2: return list(items)
    mid=len(items)//2; left=merge_sort(items[:mid],key); right=merge_sort(items[mid:],key); out=[]; i=j=0
    while i<len(left) and j<len(right):
        if key(left[i]) <= key(right[j]): out.append(left[i]); i+=1
        else: out.append(right[j]); j+=1
    return out+left[i:]+right[j:]

class DependencyGraph:
    def __init__(self): self.edges={}
    def add_job(self, job_id): self.edges.setdefault(job_id,set())
    def set_dependencies(self, job_id, deps):
        if job_id not in self.edges: raise ValueError('Unknown job')
        if job_id in deps: raise ValueError('A job cannot depend on itself')
        if any(d not in self.edges for d in deps): raise ValueError('Dependency does not exist')
        old=self.edges[job_id]; self.edges[job_id]=set(deps)
        try: self.topological_order()
        except ValueError: self.edges[job_id]=old; raise
    def topological_order(self):
        temporary=set(); permanent=set(); result=[]
        def visit(v):
            if v in temporary: raise ValueError('Circular dependency detected')
            if v in permanent: return
            temporary.add(v)
            for d in self.edges.get(v,set()): visit(d)
            temporary.remove(v); permanent.add(v); result.append(v)
        for v in self.edges: visit(v)
        return result
    def ready(self, job_id, completed): return all(d in completed for d in self.edges.get(job_id,set()))
    def snapshot(self): return {k:sorted(v) for k,v in self.edges.items()}
    def bfs(self, start):
        """Traverse from a prerequisite to the jobs that depend on it."""
        if start not in self.edges: return []
        seen={start}; queue=[start]; order=[]
        while queue:
            node=queue.pop(0); order.append(node)
            dependents=sorted(job for job,deps in self.edges.items() if node in deps)
            for neighbor in dependents:
                if neighbor not in seen: seen.add(neighbor); queue.append(neighbor)
        return order

class BSTNode:
    def __init__(self, key, value):
        self.key, self.value = key, value
        self.left = self.right = None

class JobSearchTree:
    """Binary search tree index for fast job-ID lookup in the in-memory registry."""
    def __init__(self): self.root = None; self._size = 0
    def insert(self, key, value):
        if self.root is None: self.root = BSTNode(key, value); self._size += 1; return
        cur = self.root
        while True:
            if key == cur.key: cur.value = value; return
            side = 'left' if key < cur.key else 'right'
            if getattr(cur, side) is None:
                setattr(cur, side, BSTNode(key, value)); self._size += 1; return
            cur = getattr(cur, side)
    def search(self, key):
        cur = self.root
        while cur:
            if key == cur.key: return cur.value
            cur = cur.left if key < cur.key else cur.right
        return None
    def inorder(self):
        result=[]
        def walk(node):
            if node:
                walk(node.left); result.append(node.value); walk(node.right)
        walk(self.root); return result
    def get_size(self): return self._size

def binary_search(items, target, key=lambda x:x):
    """Return the matching item from an ascending sequence, or None."""
    low, high = 0, len(items)-1
    while low <= high:
        mid=(low+high)//2; value=key(items[mid])
        if value == target: return items[mid]
        if value < target: low=mid+1
        else: high=mid-1
    return None

def greedy_schedule(jobs, completed, graph):
    """Greedy choice: among dependency-ready jobs, choose highest priority,
    then earliest deadline, then earliest start date and stable ID.
    """
    pending=LinkedQueue()
    for job in sorted(jobs,key=lambda j:j.get('created_at','')):
        if job['status']=='Scheduled': pending.enqueue(job)
    eligible=[j for j in pending.contents() if graph.ready(j['id'],completed)]
    eligible=sorted(eligible,key=lambda j:(j.get('end_date','9999-12-31'),j.get('start_date','9999-12-31'),j.get('id','')))
    priority_queue=LinkedPriorityQueue()
    for job in eligible: priority_queue.enqueue(job)
    return priority_queue.contents()
