/**
 * @name Resolved call edges with the enclosing callable (CodeQL standard call resolution)
 * @kind table
 * @id mcp-tri/edges
 */
import python
import semmle.python.dataflow.new.internal.DataFlowDispatch as D

from D::DataFlowCall call, D::DataFlowCallable src, D::DataFlowCallable target, Location cl, Location sl, Location tl
where
  target = D::viableCallable(call) and
  src = call.getEnclosingCallable() and
  cl = call.getLocation() and
  sl = src.getLocation() and
  tl = target.getLocation()
select sl.getFile().getRelativePath(), sl.getStartLine(), src.toString(),
  cl.getStartLine(), call.toString(),
  tl.getFile().getRelativePath(), tl.getStartLine(), target.toString()
