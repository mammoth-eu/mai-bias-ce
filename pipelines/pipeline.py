from typing import Dict, List
from kfp import compiler, components, dsl

model_onnx = components.load_component_from_file("/var/lib/components_yaml/model_onnx.yaml")
data_auto_csv = components.load_component_from_file("/var/lib/components_yaml/data_auto_csv.yaml")
model_card = components.load_component_from_file("/var/lib/components_yaml/model_card.yaml")

@dsl.pipeline(
	name='Run Components'
)
def pipeline(model_onnx__params:Dict, data_auto_csv__params:Dict, sensitive:List, model_card__params:Dict):
	model_onnx_task = model_onnx(model_onnx__params=model_onnx__params)
	data_auto_csv_task = data_auto_csv(data_auto_csv__params=data_auto_csv__params)
	model_card_task = model_card(model_card__params=model_card__params, sensitive=sensitive, dataset=data_auto_csv_task.outputs['output'], model=model_onnx_task.outputs['output'])


compiler.Compiler().compile(pipeline, "/var/lib/pipelines/pipeline.yaml")