"""Native worker task completion guards, tested through the production wrappers."""
def mutant(n, file, old, new, expected):
    return dict(id=f'IOS-WORK{n}',milestone='IOS',area='worker auto deselection',
                file='platform/ios/game/'+file,test='ios-touch-context',fault=expected,
                old=old,new=new,expect='FAIL '+expected)

WORKER_MUTANTS=[
    mutant(1,'TouchGameTarget.cpp','if(task&&current==frame)','if(false&&task&&current==frame)',
           'accepted native worker gather deselects after raw dispatch'),
    mutant(2,'TouchGameTarget.cpp','||(flags&1)||','||false||',
           'queued worker orders preserve selection'),
    mutant(3,'WorkerTask.h','||!(category&0x10)||','||false||',
           'hero task preserves selection'),
    mutant(4,'TouchGameTarget.cpp','frame.workers==refrozen::ios::workerSelection(readGuest)','true',
           'changed selection is never cleared'),
    mutant(5,'TouchGameTarget.cpp','~ContextRestore(){c=saved;}','~ContextRestore(){}',
           'auto deselect restores interrupted context'),
    mutant(6,'TouchGameTarget.cpp','generation!=actualGeneration','false',
           'stale target packet preserves selection'),
    mutant(7,'TouchGameTarget.cpp','return frame->buildOrder==order;','return false;',
           'accepted build placement deselects workers'),
    mutant(8,'TouchGameTarget.cpp','if(frame.token&&(frame.button==1||frame.button==4))','if(frame.button==1||frame.button==4)',
           'physical worker orders preserve selection'),
    mutant(9,'TouchGameTarget.cpp','  Original(c);','  (void)Original;',
           'original packet implementation always executes'),
]

WORKER_TESTS={'ios-worker-hooks':'test_ios_worker_hooks.py'}
WORKER_MUTANTS.extend([
    dict(id='IOS-WORK10',milestone='IOS',area='worker hook cache',file='scripts/ios/prepare_worker_hooks.py',test='ios-worker-hooks',fault='retain unwrapped definitions',old='data.replace(old, new, 1)',new='data',expect='FAIL body or table reference changed'),
    dict(id='IOS-WORK11',milestone='IOS',area='worker hook cache',file='scripts/ios/prepare_worker_hooks.py',test='ios-worker-hooks',fault='accept duplicate definitions',old='if len(found) != 1 or',new='if not found or',expect='FAIL duplicate definitions accepted'),
])
