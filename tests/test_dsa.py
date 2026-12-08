import unittest
from dsa.structures import JobLinkedList, LinkedQueue, LinkedPriorityQueue, LinkedStack, DependencyGraph, JobSearchTree, binary_search, greedy_schedule, merge_sort, linear_search

class DsaTests(unittest.TestCase):
 def test_linked_list(self):
  ll=JobLinkedList(); self.assertIsNone(ll.search('x')); a={'id':'a'};ll.insert(a);ll.insert({'id':'b'});self.assertEqual(ll.get_size(),2);self.assertIs(ll.search('a'),a);self.assertEqual(ll.delete('a'),a);self.assertEqual([x['id'] for x in ll.traverse()],['b']);ll.delete('b');self.assertEqual(ll.get_size(),0)
 def test_queue(self):
  q=LinkedQueue();self.assertTrue(q.is_empty());self.assertIsNone(q.dequeue());q.enqueue(1);q.enqueue(2);self.assertEqual(q.peek(),1);self.assertEqual(q.dequeue(),1);self.assertEqual(q.dequeue(),2);self.assertIsNone(q.front);self.assertIsNone(q.rear)
 def test_priority_stable(self):
  q=LinkedPriorityQueue()
  for j in [{'id':'m1','priority':'Medium'},{'id':'h','priority':'High'},{'id':'m2','priority':'Medium'},{'id':'l','priority':'Low'}]:q.enqueue(j)
  self.assertEqual([x['id'] for x in q.contents()],['h','m1','m2','l'])
 def test_stack(self):
  s=LinkedStack();self.assertIsNone(s.pop());s.push('a');s.push('b');self.assertEqual(s.peek(),'b');self.assertEqual(s.pop(),'b');self.assertEqual(s.pop(),'a');self.assertTrue(s.is_empty())
 def test_search_sort(self):
  xs=[{'id':'1','title':'Beta'},{'id':'2','title':'alpha'}];self.assertEqual(linear_search(xs,'ALP')[0]['id'],'2');self.assertEqual([x['title'] for x in merge_sort(xs,lambda x:x['title'].lower())],['alpha','Beta']);self.assertEqual(merge_sort([],lambda x:x),[])
 def test_graph(self):
  g=DependencyGraph()
  for x in 'abc':g.add_job(x)
  g.set_dependencies('b',['a']);g.set_dependencies('c',['b']);self.assertEqual(g.topological_order(),['a','b','c'])
  with self.assertRaises(ValueError):g.set_dependencies('a',['c'])
 def test_bst_and_binary_search(self):
  tree=JobSearchTree()
  for key in ['JOB-002','JOB-001','JOB-003']: tree.insert(key,{'id':key})
  self.assertEqual(tree.search('JOB-001')['id'],'JOB-001')
  self.assertIsNone(tree.search('JOB-999'))
  self.assertEqual([x['id'] for x in tree.inorder()],['JOB-001','JOB-002','JOB-003'])
  rows=[{'id':'JOB-001'},{'id':'JOB-002'}]
  self.assertEqual(binary_search(rows,'JOB-002',key=lambda x:x['id'])['id'],'JOB-002')
  self.assertIsNone(binary_search(rows,'JOB-009',key=lambda x:x['id']))
 def test_breadth_first_and_greedy_scheduler(self):
  graph=DependencyGraph()
  for key in ['A','B','C']: graph.add_job(key)
  graph.set_dependencies('B',['A']); graph.set_dependencies('C',['A'])
  tree_graph=DependencyGraph()
  for key in ['A','B','C']: tree_graph.add_job(key)
  tree_graph.set_dependencies('B',['A']); tree_graph.set_dependencies('C',['A'])
  self.assertEqual(tree_graph.bfs('A'),['A','B','C'])
  jobs=[{'id':'A','status':'Scheduled','priority':'Low','end_date':'2026-11-10','start_date':'2026-11-01'}, {'id':'B','status':'Scheduled','priority':'High','end_date':'2026-11-20','start_date':'2026-11-02'}, {'id':'C','status':'Scheduled','priority':'High','end_date':'2026-11-08','start_date':'2026-11-02'}]
  self.assertEqual(greedy_schedule(jobs,set(),graph)[0]['id'],'A')
  self.assertEqual(greedy_schedule(jobs,{'A'},graph)[0]['id'],'C')
  independent_graph=DependencyGraph(); independent_graph.add_job('LOW'); independent_graph.add_job('HIGH')
  independent=[{'id':'LOW','status':'Scheduled','priority':'Low','end_date':'2026-11-01','start_date':'2026-11-01'},{'id':'HIGH','status':'Scheduled','priority':'High','end_date':'2026-11-30','start_date':'2026-11-01'}]
  self.assertEqual(greedy_schedule(independent,set(),independent_graph)[0]['id'],'HIGH')
if __name__=='__main__':unittest.main()
