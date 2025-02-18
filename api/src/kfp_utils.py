# Generate pipeline functions
import kfp
import re

"""
    When creating a KFP pipeline, the inputs are connected
    via the input of the second component and the outputs of
    the first component. This function compares the outputs of the first component
    with the inputs of the second component and returns True
    if they are the same and False if not.
    Parameters:
        first_component: first component to compare (outputs)
        second_component: second component to compare (inputs)
"""


def compare_input_output_component(first_component, second_component):
    outputs = first_component.component_spec.outputs
    inputs = second_component.component_spec.inputs
    # We know that connections between components are done using KFP system. types. So what we are
    # going to do is to find the outputs of the first component and the inputs of the second
    # component and compare them ONLY if they have system. inside their type.
    system_outputs = []
    system_inputs = []
    for key in outputs.keys():
        if "system." in outputs[key].type:
            system_outputs.append(outputs[key].type)
    for key in inputs.keys():
        if "system." in inputs[key].type:
            system_inputs.append(inputs[key].type)
    # Now we have the list of inputs and outputs that are system. types. We need to compare them
    if system_outputs == system_inputs:
        return True
    else:
        return False


"""
    This function generates the pipeline function from the
    first component in the pipeline.
    Parameters:
        name: name of the pipeline
        components: list of components already uploaded
    Returns:
        pipeline_string: pipeline function
"""


def generate_pipeline_function(name: str, components: list):
    pipeline_string = "@dsl.pipeline(\n"  # WAS pipeline_string = "@kfp.dsl.pipeline(\n"
    pipeline_string += f"\tname='{name}'\n"
    pipeline_string += ")\n"
    # first component mandatory inputs
    pipeline_string += "def pipeline("
    parameters_string = ""
    # Regular expression to match multiple occurrences of sensitive:List
    pattern = r"(sensitive:List,*\s*)"
    for component in components:
        for input in component._component_inputs:
            input_type = component.component_spec.inputs[input].type
            if "String" in input_type:
                input_type = "str"
            if "system" not in input_type:
                if parameters_string == "":
                    parameters_string += f"{input}:{input_type}"
                else:
                    parameters_string += f", {input}:{input_type}"
    clean_parameters_string = re.sub(pattern, "", parameters_string)
    pipeline_string += clean_parameters_string.rstrip().rstrip(',') + ", sensitive:List):\n"
    return pipeline_string


"""
    This function separates root components, those that does not need inputs from other components,
    from leaves components, those that need at least one input from other components.
    Parameters:
        component_list: list of components
    Returns:
        root_components: list of root components
        leaves_components: list of leaves components
"""


def check_components(component_list: list):
    root_components = []
    leaves_components = []

    for component in component_list:
        # if any of the inputs of the component has "system." as type, then it is a leaves component
        if any(
            "system." in input.type
            for input in component.component_spec.inputs.values()
        ):
            leaves_components.append(component)
        else:
            root_components.append(component)

    return root_components, leaves_components


"""
    This function creates the line of code for a root component

    Note: from the discussion made on 29/04, conf file is deleted from the parameters.
    This is because the value of each one of the parameters will be passed when
    the pipeline is sent to the KFP server.

    Parameters:
        component: component to create the line
    Returns:
        pipeline_string: line of code for the component
"""


def create_root_component_line(component):
    pipeline_string = ""
    pipeline_string += (
        f"\t{component.component_spec.name}_task = {component.component_spec.name}("
    )
    root_component_params = ""
    for input in component.component_spec.inputs.keys():
        if root_component_params == "":
            root_component_params += f"{input}={input}"
        else:
            root_component_params += f", {input}={input}"
    pipeline_string += root_component_params + ")\n"
    return pipeline_string


"""
    This function creates the line of code for every leave component
    (those that are not root components)

    Note: from the discussion made on 29/04, conf file is deleted from the parameters.
    This is because the value of each one of the parameters will be passed when
    the pipeline is sent to the KFP server.

    Parameters:
        component: component to create the line
        inputs_from_other_components: list of inputs from other components
    Returns:
        component_line: line of code for the component
"""


def create_task_line(component, inputs_from_other_components):
    component_line = (
        f"\t{component.component_spec.name}_task = {component.component_spec.name}("
    )

    for input in component.component_spec.inputs.keys():
        if (
            component.component_spec.inputs[input].optional is False
            and "system." in component.component_spec.inputs[input].type
        ):
            for input_from_other_component in inputs_from_other_components:
                if input in input_from_other_component:
                    component_line += f", {input_from_other_component}"
        else:
            component_line += (
                f", {input}={input}"  # check_conf_file(component, input, conf_file)
            )
    component_line += ")\n"
    return component_line


"""
    This function check if the input type is the same that at least one of the
    outputs from the component.
    Parameters:
        component: component to check
        input: input to check
    Returns:
        if the input type is the same, the piece of line to add to the pipeline string.
        else None.
"""


def looking_for_outputs(component, input):
    for output in component.component_spec.outputs.keys():
        if component.component_spec.outputs[output].type == input.type:
            return f"{component.component_spec.name}_task.outputs['{output}']"
    return None


"""
    This function creates the pipeline body from a list of components,
    oncatenating the joining lines between them.
    Parameters:
        components: list of components
    Returns:
        pipeline_string: pipeline body
"""


def create_pipeline_body(components: list, conf_file: str = "conf.yaml"):
    pipeline_string = ""
    root_components, leaves_components = check_components(components)
    for root in root_components:
        pipeline_string += create_root_component_line(root)
    for leaf in leaves_components:
        rest_leaves = [comp for comp in leaves_components if comp != leaf]
        inputs_from_other_components = []
        # Find the inputs that has "system." as type
        for input in leaf.component_spec.inputs.keys():
            if "system." in leaf.component_spec.inputs[input].type:
                # Look for in the roots one component that has same type of output
                for root in root_components:
                    output_component = looking_for_outputs(
                        root, leaf.component_spec.inputs[input]
                    )
                    if output_component:
                        inputs_from_other_components.append(
                            f"{input}={output_component}"
                        )
                # Look in the rest of leaves - removing from leaves_components
                if rest_leaves:
                    # rest_leaves.remove(leaf)
                    for rest_leaf in rest_leaves:
                        output_component = looking_for_outputs(
                            rest_leaf, leaf.component_spec.inputs[input]
                        )
                        if output_component:
                            inputs_from_other_components.append(
                                f"{input}={output_component}"
                            )
        pipeline_string += create_task_line(leaf, inputs_from_other_components)
    pipeline_string = pipeline_string.replace("(, ", "(")
    pipeline_string = pipeline_string.replace("-", "_")
    return pipeline_string


"""
    Function to submit a pipeline to the KFP server.
    Parameters:
        client: KFP client url
        yaml_file: path to the yaml file
        args: dictionary with the arguments to pass to the pipeline
    Returns:
        run_id: id of the run
"""


def submit_default_pipeline(
    client: str, yaml_file: str, args: dict, caching: bool = False
) -> str:
    client = kfp.Client(host=client)

    result = client.create_run_from_pipeline_package(
        yaml_file,
        arguments=args,
        enable_caching=caching,
    )

    print(result)
    return result.run_id
