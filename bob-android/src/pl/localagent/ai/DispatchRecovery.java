package pl.localagent.ai;
import java.util.ArrayList;
import java.util.List;
/** Read-only matching on a freshly created random task branch. */
final class DispatchRecovery {
    static final class Run {
        final String id,workflow,branch,sha,event;
        Run(String id,String workflow,String branch,String sha,String event){
            this.id=id;this.workflow=workflow;this.branch=branch;this.sha=sha;this.event=event;
        }
    }
    static List<String> matches(int total,List<Run> rows,String workflow,String branch,String sha){
        if(rows==null||total!=rows.size()||rows.size()>100)return null;
        List<String> result=new ArrayList<>();
        for(Run row:rows){
            if(row==null||!row.id.matches("[1-9][0-9]{0,20}")||!row.workflow.matches("[1-9][0-9]{0,20}")||!row.sha.matches("[0-9a-f]{40}")||row.branch.isEmpty()||row.event.isEmpty())return null;
            if(workflow.equals(row.workflow)&&branch.equals(row.branch)&&sha.equals(row.sha)&&"workflow_dispatch".equals(row.event))result.add(row.id);
        }
        return result;
    }
}
