from typing import Dict, List
from kfp import compiler, components, dsl

no_model = components.load_component_from_file("/var/lib/components_yaml/no_model.yaml")
data_auto_csv = components.load_component_from_file("/var/lib/components_yaml/data_auto_csv.yaml")
sklearn_audit = components.load_component_from_file("/var/lib/components_yaml/sklearn_audit.yaml")

@dsl.pipeline(
	name='testrun2'
)
def pipeline(no_model__params:Dict, data_auto_csv__params:Dict, sklearn_audit__params:Dict, sensitive:List):
	no_model_task = no_model(no_model__params=no_model__params)
	data_auto_csv_task = data_auto_csv(data_auto_csv__params=data_auto_csv__params)
	sklearn_audit_task = sklearn_audit(sensitive=sensitive, sklearn_audit__params=sklearn_audit__params, dataset=data_auto_csv_task.outputs['output'], model=no_model_task.outputs['output'])


compiler.Compiler().compile(pipeline, "/var/lib/pipelines/pipeline.yaml")